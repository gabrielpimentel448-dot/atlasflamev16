"""
Tradutor Multimodal Open-Source: Meta SeamlessM4T v2 (T2TT, S2TT, T2ST).
"""

import argparse
import scipy.io.wavfile as wavfile
import torch
import torchaudio
from transformers import AutoProcessor, SeamlessM4Tv2Model


class SeamlessM4TTranslator:
    def __init__(self, model_id: str = "facebook/seamless-m4t-v2-large"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.processor = AutoProcessor.from_pretrained(model_id)
        self.model = SeamlessM4Tv2Model.from_pretrained(model_id).to(self.device)
        self.sample_rate = self.model.config.sampling_rate

    @torch.inference_mode()
    def text_to_text(self, text: str, src_lang: str = "eng", tgt_lang: str = "por") -> str:
        inputs = self.processor(text=text, src_lang=src_lang, return_tensors="pt").to(self.device)
        tokens = self.model.generate(**inputs, tgt_lang=tgt_lang, generate_speech=False)
        return self.processor.decode(tokens[0].tolist()[0], skip_special_tokens=True)

    @torch.inference_mode()
    def speech_to_text(self, audio_path: str, tgt_lang: str = "por") -> str:
        waveform, sr = torchaudio.load(audio_path)
        if sr != 16000:
            waveform = torchaudio.functional.resample(waveform, orig_freq=sr, new_freq=16000)
        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)
        inputs = self.processor(audios=waveform.squeeze(0), sampling_rate=16000, return_tensors="pt").to(self.device)
        tokens = self.model.generate(**inputs, tgt_lang=tgt_lang, generate_speech=False)
        return self.processor.decode(tokens[0].tolist()[0], skip_special_tokens=True)

    @torch.inference_mode()
    def text_to_speech_translation(
        self, text: str, src_lang: str = "eng", tgt_lang: str = "por", out_wav: str = "out_pt.wav"
    ) -> str:
        inputs = self.processor(text=text, src_lang=src_lang, return_tensors="pt").to(self.device)
        audio_array = self.model.generate(**inputs, tgt_lang=tgt_lang)[0].cpu().numpy().squeeze()
        wavfile.write(out_wav, rate=self.sample_rate, data=audio_array)
        return out_wav


def main():
    parser = argparse.ArgumentParser(description="Meta SeamlessM4T v2 Multimodal Translator")
    parser.add_argument("--mode", choices=["t2t", "s2t", "t2s"], default="t2t")
    parser.add_argument("--src", default="eng")
    parser.add_argument("--tgt", default="por")
    parser.add_argument("--text", default="Hello! This audio was translated by an open-source AI.")
    parser.add_argument("--audio", help="Caminho WAV/MP3 para modo s2t")
    parser.add_argument("--out-wav", default="translated_audio.wav")
    args = parser.parse_args()

    engine = SeamlessM4TTranslator()
    if args.mode == "t2t":
        print(engine.text_to_text(args.text, args.src, args.tgt))
    elif args.mode == "s2t":
        if not args.audio:
            raise ValueError("Informe --audio para o modo s2t")
        print(engine.speech_to_text(args.audio, args.tgt))
    elif args.mode == "t2s":
        print("Áudio traduzido salvo em:", engine.text_to_speech_translation(args.text, args.src, args.tgt, args.out_wav))


if __name__ == "__main__":
    main()
