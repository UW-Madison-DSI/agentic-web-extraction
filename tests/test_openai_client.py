"""OpenAIProvider builds a real SDK client (#7).

openai builds on httpx2 since 2.47, and httpx2>=2.17 rejects any timeout that
is not its own class, so passing `httpx.Timeout` made every `extract()` fail
before the first LLM call. Building the provider is enough to catch that; no
request is sent.
"""

import openai
import pytest
from pydantic import SecretStr

from agentic_web_extraction.config import Settings
from agentic_web_extraction.providers import openai_provider
from agentic_web_extraction.providers.openai_provider import OpenAIProvider


@pytest.mark.parametrize("use_flex", [False, True])
def test_provider_builds_with_installed_sdk(use_flex: bool) -> None:
    settings = Settings(llm_cache="", log_file="").model_copy(
        update={"openai_api_key": SecretStr("sk-test"), "use_flex": use_flex}
    )
    provider = OpenAIProvider(settings=settings)

    timeout = provider._client.timeout
    assert isinstance(timeout, openai.Timeout)
    assert timeout.connect == 30.0
    expected = (
        openai_provider._TIMEOUT_FLEX if use_flex else openai_provider._TIMEOUT_STANDARD
    )
    assert timeout.read == expected
