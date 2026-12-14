
import json
import pytest

from unittest.mock import Mock
from backend.conversation_engine import ConversationEngine


@pytest.fixture
def profile():
    return {
        "resident_id": "fictional_001",
        "profile_status": "approved",
        "identity": {
            "display_name": "آقای احمدی"
        },
        "consent": {
            "ai_conversation": True,
            "personalization": True,
            "cloud_processing": True
        }
    }


@pytest.fixture
def ai_provider():
    return Mock(return_value="سلام، حال شما چطور است؟")


@pytest.fixture
def create_engine(tmp_path, ai_provider):

    def _create(profile):
        path = tmp_path / "resident.json"

        path.write_text(
            json.dumps(profile, ensure_ascii=False),
            encoding="utf-8"
        )

        return ConversationEngine(path, ai_provider)

    return _create


def test_successful_response(
    profile, create_engine, ai_provider
):
    engine = create_engine(profile)

    response = engine.respond("سلام سانی")

    assert response == "سلام، حال شما چطور است؟"
    ai_provider.assert_called_once()


@pytest.mark.parametrize("message", ["", " ", "\n"])
def test_empty_message(
    message, profile, create_engine, ai_provider
):
    engine = create_engine(profile)

    with pytest.raises(ValueError):
        engine.respond(message)

    ai_provider.assert_not_called()


@pytest.mark.parametrize("message", [None, 123, []])
def test_invalid_message_type(
    message, profile, create_engine, ai_provider
):
    engine = create_engine(profile)

    with pytest.raises(ValueError):
        engine.respond(message)

    ai_provider.assert_not_called()


def test_ai_consent_denied(
    profile, create_engine, ai_provider
):
    profile["consent"]["ai_conversation"] = False
    engine = create_engine(profile)

    with pytest.raises(PermissionError):
        engine.respond("سلام")

    ai_provider.assert_not_called()


def test_cloud_consent_denied(
    profile, create_engine, ai_provider
):
    profile["consent"]["cloud_processing"] = False
    engine = create_engine(profile)

    with pytest.raises(PermissionError):
        engine.respond("سلام")

    ai_provider.assert_not_called()


def test_personalized_prompt(
    profile, create_engine, ai_provider
):
    engine = create_engine(profile)
    engine.respond("سلام")

    system_prompt, message = ai_provider.call_args.args

    assert "آقای احمدی" in system_prompt
    assert message == "سلام"


def test_personalization_disabled(
    profile, create_engine, ai_provider
):
    profile["consent"]["personalization"] = False
    engine = create_engine(profile)

    engine.respond("سلام")

    system_prompt, _ = ai_provider.call_args.args

    assert "آقای احمدی" not in system_prompt


def test_draft_profile_blocked(
    profile, create_engine, ai_provider
):
    profile["profile_status"] = "draft"
    engine = create_engine(profile)

    with pytest.raises(PermissionError):
        engine.respond("سلام")

    ai_provider.assert_not_called()


def test_message_whitespace_removed(
    profile, create_engine, ai_provider
):
    engine = create_engine(profile)

    engine.respond("  سلام  ")

    _, message = ai_provider.call_args.args

    assert message == "سلام"


def test_provider_failure(
    profile, create_engine, ai_provider
):
    ai_provider.side_effect = RuntimeError(
        "AI service unavailable"
    )

    engine = create_engine(profile)

    with pytest.raises(RuntimeError):
        engine.respond("سلام")
