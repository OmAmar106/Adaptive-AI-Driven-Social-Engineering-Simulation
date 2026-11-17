"""Language and predefined synthetic-voice definitions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LanguageDefinition:
    code: str
    kokoro_code: str
    default_voice: str
    voices: tuple[str, ...]
    dependency_extra: str | None = None


LANGUAGES: dict[str, LanguageDefinition] = {
    "en-us": LanguageDefinition("en-us", "a", "af_heart", (
        "af_heart", "af_bella", "af_aoede", "af_kore", "af_nicole",
        "af_sarah", "am_fenrir", "am_michael", "am_puck",
    )),
    "en-gb": LanguageDefinition("en-gb", "b", "bf_emma", (
        "bf_alice", "bf_emma", "bf_isabella", "bf_lily", "bm_daniel",
        "bm_fable", "bm_george", "bm_lewis",
    )),
    "es": LanguageDefinition("es", "e", "ef_dora", ("ef_dora", "em_alex", "em_santa")),
    "fr-fr": LanguageDefinition("fr-fr", "f", "ff_siwis", ("ff_siwis",)),
    "hi": LanguageDefinition("hi", "h", "hf_alpha", ("hf_alpha", "hf_beta", "hm_omega", "hm_psi")),
    "it": LanguageDefinition("it", "i", "if_sara", ("if_sara", "im_nicola")),
    "pt-br": LanguageDefinition("pt-br", "p", "pf_dora", ("pf_dora", "pm_alex", "pm_santa")),
    "ja": LanguageDefinition("ja", "j", "jf_alpha", (
        "jf_alpha", "jf_gongitsune", "jf_nezumi", "jf_tebukuro", "jm_kumo",
    ), "ja"),
    "zh": LanguageDefinition("zh", "z", "zf_xiaoxiao", (
        "zf_xiaobei", "zf_xiaoni", "zf_xiaoxiao", "zf_xiaoyi", "zm_yunjian",
        "zm_yunxi", "zm_yunxia", "zm_yunyang",
    ), "zh"),
}

LANGUAGE_ALIASES = {
    "en": "en-us", "en_us": "en-us", "en-gb": "en-gb", "en_gb": "en-gb",
    "fr": "fr-fr", "fr_fr": "fr-fr", "pt": "pt-br", "pt_br": "pt-br",
    "zh-cn": "zh", "zh_cn": "zh", "jp": "ja",
}


def canonical_language(language: str) -> str:
    normalized = language.strip().lower()
    return LANGUAGE_ALIASES.get(normalized, normalized)
