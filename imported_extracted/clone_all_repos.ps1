$DestDir = "github_open_source_translation_suite_v4"
New-Item -ItemType Directory -Force -Path $DestDir | Out-Null
Set-Location $DestDir

$Repos = @(
  "https://github.com/argosopentech/argos-translate.git",
  "https://github.com/LibreTranslate/LibreTranslate.git",
  "https://github.com/LibreTranslate/LTEngine.git",
  "https://github.com/Tencent-Hunyuan/HY-MT.git",
  "https://github.com/eole-nlp/eole.git",
  "https://github.com/OpenNMT/OpenNMT-py.git",
  "https://github.com/OpenNMT/CTranslate2.git",
  "https://github.com/facebookresearch/seamless_communication.git",
  "https://github.com/facebookresearch/fairseq.git",
  "https://github.com/facebookresearch/fairseq2.git",
  "https://github.com/Helsinki-NLP/Opus-MT.git",
  "https://github.com/Helsinki-NLP/OPUS-MT-train.git",
  "https://github.com/Helsinki-NLP/OpusFilter.git",
  "https://github.com/bitextor/bicleaner.git",
  "https://github.com/google/sentencepiece.git",
  "https://github.com/marian-nmt/marian.git",
  "https://github.com/awslabs/sockeye.git",
  "https://github.com/joeynmt/joeynmt.git",
  "https://github.com/dsfsi/mt-finetune-nllb.git",
  "https://github.com/barbaroo/finetune_translation.git",
  "https://github.com/hiyouga/LLaMA-Factory.git",
  "https://github.com/fe1ixxu/ALMA.git",
  "https://github.com/deep-spin/tower-eval.git",
  "https://github.com/Max-Lee-explore/agentic-ai-translation-company.git",
  "https://github.com/Unbabel/COMET.git",
  "https://github.com/mjpost/sacrebleu.git",
  "https://github.com/mozilla/translations.git",
  "https://github.com/huggingface/transformers.js.git",
  "https://github.com/MikkoParkkola/translate-browser-extension.git",
  "https://github.com/jammaru/sakutto.git",
  "https://github.com/fishjar/kiss-translator.git",
  "https://github.com/zyddnys/manga-image-translator.git",
  "https://github.com/jianchang512/pyvideotrans.git",
  "https://github.com/Huanshere/VideoLingo.git",
  "https://github.com/PDFMathTranslate/PDFMathTranslate.git",
  "https://github.com/yihong0618/bilingual_book_maker.git",
  "https://github.com/neosun100/translategemma.git",
  "https://github.com/ByteDance-Seed/Seed-X-7B.git",
  "https://github.com/ufal/SimulStreaming.git",
  "https://github.com/SYSTRAN/faster-whisper.git",
  "https://github.com/modernmt/modernmt.git",
  "https://github.com/funstory-ai/BabelDOC.git",
  "https://github.com/pot-app/pot-desktop.git",
  "https://github.com/FilipePS/Traduzir-paginas-web.git"
)

foreach ($repo in $Repos) {
  $name = [System.IO.Path]::GetFileNameWithoutExtension($repo)
  if (Test-Path $name) {
    Write-Host "[SKIP] $name já existe."
  } else {
    Write-Host "[CLONE] $repo"
    git clone --depth 1 $repo
  }
}

Write-Host "Concluído! Todos os 44 repositórios salvos em $(Get-Location)"
