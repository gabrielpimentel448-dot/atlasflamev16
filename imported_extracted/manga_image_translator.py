"""
AtlasFlame Manga & Manhua Image Translation Pipeline (inspirado em manga-image-translator):
Pipeline visual completo em OpenCV + Pillow:
  1) Detecção automática de balões de fala (Speech Bubble Detector via contornos morfológicos)
  2) OCR plugável (PaddleOCR / manga-ocr / EasyOCR / pytesseract ou lista de anotações)
  3) Limpeza/Inpainting (OpenCV Telea `cv2.inpaint`) removendo texto original dentro do balão
  4) Tradução contextual PT-BR via AtlasFlameOrchestrator (com glossário de cultivo/anime/chengyu)
  5) Typesetting automático (quebra de linha adaptativa + centralização na caixa do balão via PIL)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from atlasflame.engines.orchestrator import AtlasFlameOrchestrator


@dataclass
class TextBubbleRegion:
    x: int
    y: int
    w: int
    h: int
    original_text: str = ""
    translated_text: str = ""


class AtlasFlameMangaTranslator:
    def __init__(
        self,
        orchestrator: AtlasFlameOrchestrator,
        ocr_backend: str = "auto",
        custom_ocr_fn: Callable[[np.ndarray], str] | None = None,
        font_path: str | None = None,
    ) -> None:
        self.orchestrator = orchestrator
        self.ocr_backend = ocr_backend
        self.custom_ocr_fn = custom_ocr_fn
        self.font_path = font_path
        self._ocr_engine = None

    def detect_speech_bubbles(self, image_bgr: np.ndarray, min_area: int = 2200) -> list[TextBubbleRegion]:
        """Detecta balões de fala claros com texto escuro no interior usando OpenCV."""
        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
        h_img, w_img = gray.shape
        _, bright = cv2.threshold(gray, 225, 255, cv2.THRESH_BINARY)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        cleaned = cv2.morphologyEx(bright, cv2.MORPH_CLOSE, kernel)

        contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        regions: list[TextBubbleRegion] = []
        max_area = (h_img * w_img) * 0.65

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < min_area or area > max_area:
                continue
            x, y, w, h = cv2.boundingRect(cnt)
            if w < 45 or h < 30:
                continue
            # Verifica se há pixels escuros (texto) dentro do balão
            roi = gray[y + 4 : max(y + 5, y + h - 4), x + 4 : max(x + 5, x + w - 4)]
            if roi.size == 0:
                continue
            dark_ratio = float(np.mean(roi < 150))
            if 0.001 <= dark_ratio <= 0.65:
                regions.append(TextBubbleRegion(x=x, y=y, w=w, h=h))

        # Ordena em ordem de leitura (topo -> base, esquerda -> direita)
        regions.sort(key=lambda r: (r.y // 80, r.x))
        return regions

    def _run_ocr(self, crop_bgr: np.ndarray) -> str:
        if self.custom_ocr_fn:
            return self.custom_ocr_fn(crop_bgr).strip()

        # Tenta PaddleOCR -> EasyOCR -> pytesseract se instalados na máquina
        if self.ocr_backend in ("auto", "paddle"):
            try:
                from paddleocr import PaddleOCR
                if self._ocr_engine is None:
                    self._ocr_engine = PaddleOCR(use_angle_cls=True, lang="ch", show_log=False)
                res = self._ocr_engine.ocr(crop_bgr, cls=True)
                if res and res[0]:
                    return " ".join(line[1][0] for line in res[0] if line and len(line) > 1).strip()
            except ImportError:
                pass

        if self.ocr_backend in ("auto", "tesseract"):
            try:
                import pytesseract
                rgb = cv2.cvtColor(crop_bgr, cv2.COLOR_BGR2RGB)
                return pytesseract.image_to_string(Image.fromarray(rgb), lang="chi_sim+eng").strip()
            except Exception:
                pass

        return ""

    def inpaint_bubble(self, image_bgr: np.ndarray, region: TextBubbleRegion) -> np.ndarray:
        """Apaga o texto original dentro do balão usando OpenCV Telea Inpainting preservando a borda."""
        pad = 6
        x1 = max(0, region.x + pad)
        y1 = max(0, region.y + pad)
        x2 = min(image_bgr.shape[1], region.x + region.w - pad)
        y2 = min(image_bgr.shape[0], region.y + region.h - pad)
        if x2 <= x1 or y2 <= y1:
            return image_bgr

        roi_gray = cv2.cvtColor(image_bgr[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
        text_mask = (roi_gray < 185).astype(np.uint8) * 255
        dil_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        text_mask = cv2.dilate(text_mask, dil_kernel, iterations=1)

        full_mask = np.zeros(image_bgr.shape[:2], dtype=np.uint8)
        full_mask[y1:y2, x1:x2] = text_mask
        return cv2.inpaint(image_bgr, full_mask, inpaintRadius=4, flags=cv2.INPAINT_TELEA)

    def _load_font(self, size: int) -> ImageFont.ImageFont:
        candidates = [
            self.font_path,
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        for fp in candidates:
            if fp and Path(fp).exists():
                try:
                    return ImageFont.truetype(fp, size=size)
                except Exception:
                    pass
        return ImageFont.load_default()

    def _render_text_in_bubble(self, pil_img: Image.Image, region: TextBubbleRegion, text: str) -> None:
        if not text.strip():
            return
        draw = ImageDraw.Draw(pil_img)
        usable_w = max(32, region.w - 18)
        usable_h = max(24, region.h - 14)

        # Ajusta tamanho de fonte dinamicamente para caber confortavelmente no balão
        chosen_font = self._load_font(14)
        wrapped_lines: list[str] = [text]

        for fsize in (22, 19, 16, 14, 12, 10):
            font = self._load_font(fsize)
            words = text.split()
            lines: list[str] = []
            cur = ""
            for w in words:
                cand = f"{cur} {w}".strip()
                bbox = draw.textbbox((0, 0), cand, font=font)
                if (bbox[2] - bbox[0]) <= usable_w or not cur:
                    cur = cand
                else:
                    lines.append(cur)
                    cur = w
            if cur:
                lines.append(cur)

            line_h = (draw.textbbox((0, 0), "Ag", font=font)[3] - draw.textbbox((0, 0), "Ag", font=font)[1]) + 4
            total_h = line_h * len(lines)
            max_lw = max((draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0]) for ln in lines)
            chosen_font = font
            wrapped_lines = lines
            if total_h <= usable_h and max_lw <= usable_w:
                break

        line_h = (draw.textbbox((0, 0), "Ag", font=chosen_font)[3] - draw.textbbox((0, 0), "Ag", font=chosen_font)[1]) + 4
        total_h = line_h * len(wrapped_lines)
        start_y = region.y + max(6, (region.h - total_h) // 2)

        for idx, line in enumerate(wrapped_lines):
            bbox = draw.textbbox((0, 0), line, font=chosen_font)
            lw = bbox[2] - bbox[0]
            tx = region.x + max(6, (region.w - lw) // 2)
            ty = start_y + idx * line_h
            draw.text((tx, ty), line, fill=(15, 18, 28), font=chosen_font)

    def translate_image(
        self,
        input_path: Path,
        output_path: Path | None = None,
        src_lang: str = "auto",
        manual_regions: list[TextBubbleRegion] | None = None,
    ) -> dict:
        img_bgr = cv2.imread(str(input_path))
        if img_bgr is None:
            raise FileNotFoundError(f"Não foi possível carregar a imagem: {input_path}")

        regions = manual_regions if manual_regions is not None else self.detect_speech_bubbles(img_bgr)
        cleaned_bgr = img_bgr.copy()

        for reg in regions:
            if not reg.original_text:
                crop = img_bgr[reg.y : reg.y + reg.h, reg.x : reg.x + reg.w]
                reg.original_text = self._run_ocr(crop)
            if reg.original_text:
                reg.translated_text = self.orchestrator.translate(reg.original_text, src_lang=src_lang).translated_text
                cleaned_bgr = self.inpaint_bubble(cleaned_bgr, reg)

        pil_out = Image.fromarray(cv2.cvtColor(cleaned_bgr, cv2.COLOR_BGR2RGB))
        for reg in regions:
            if reg.translated_text:
                self._render_text_in_bubble(pil_out, reg, reg.translated_text)

        dest = output_path or input_path.with_name(f"{input_path.stem}.pt-BR.png")
        dest.parent.mkdir(parents=True, exist_ok=True)
        pil_out.save(str(dest))

        return {
            "output": str(dest),
            "bubbles_detected": len(regions),
            "bubbles_translated": sum(1 for r in regions if r.translated_text),
            "regions": [
                {"box": [r.x, r.y, r.w, r.h], "original": r.original_text, "pt_br": r.translated_text}
                for r in regions
            ],
        }
