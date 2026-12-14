
import json
import pytest

from backend.persona_engine import PersonaEngine


@pytest.fixture
def fictional_profile():
    return {
        "resident_id": "test_001",
        "profile_status": "approved",
        "language": {
            "primary": "Persian",
            "locale": "fa-IR"
        },
        "identity": {
            "display_name": "آقای احمدی"
        },
        "preferences": {
            "interests": ["موسیقی", "باغبانی"]
        },
        "consent": {
            "ai_conversation": True,
            "personalization": True,
            "cloud_processing": True,
            "long_term_memory": False
        }
    }


@pytest.fixture
def create_engine(tmp_path):

    def _create(profile):
        profile_path = tmp_path / "profile.json"

        profile_path.write_text(
            json.dumps(profile, ensure_ascii=False),
            encoding="utf-8"
        )

        return PersonaEngine(profile_path)

    return _create


def test_load_valid_profile(
    fictional_profile, create_engine
):
    engine = create_engine(fictional_profile)

    assert engine.profile["resident_id"] == "test_001"


def test_missing_profile(tmp_path):

    with pytest.raises(FileNotFoundError):
        PersonaEngine(tmp_path / "missing.json")


def test_invalid_json(tmp_path):

    path = tmp_path / "invalid.json"
    path.write_text("invalid json", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        PersonaEngine(path)


def test_ai_consent_denied(
    fictional_profile, create_engine
):
    fictional_profile["consent"]["ai_conversation"] = False

    engine = create_engine(fictional_profile)

    with pytest.raises(PermissionError):
        engine.build_personalized_prompt()


def test_cloud_consent_denied(
    fictional_profile, create_engine
):
    fictional_profile["consent"]["cloud_processing"] = False

    engine = create_engine(fictional_profile)

    with pytest.raises(PermissionError):
        engine.build_personalized_prompt()


def test_personalization_denied(
    fictional_profile, create_engine
):
    fictional_profile["consent"]["personalization"] = False

    engine = create_engine(fictional_profile)
    prompt = engine.build_personalized_prompt()

    assert prompt == engine.base_prompt
    assert "آقای احمدی" not in prompt


def test_approved_personalization(
    fictional_profile, create_engine
):
    engine = create_engine(fictional_profile)
    prompt = engine.build_personalized_prompt()

    assert "آقای احمدی" in prompt
    assert "باغبانی" in prompt


def test_persian_characters(
    fictional_profile, create_engine
):
    engine = create_engine(fictional_profile)
    prompt = engine.build_personalized_prompt()

    assert "موسیقی" in prompt


def test_draft_profile_blocked(
    fictional_profile, create_engine
):
    fictional_profile["profile_status"] = "draft"

    engine = create_engine(fictional_profile)

    with pytest.raises(PermissionError):
        engine.build_personalized_prompt()


def test_missing_consent(
    fictional_profile, create_engine
):
    fictional_profile.pop("consent")

    engine = create_engine(fictional_profile)

    with pytest.raises(PermissionError):
        engine.build_personalized_prompt()


def test_invalid_consent_type(
    fictional_profile, create_engine
):
    fictional_profile["consent"]["ai_conversation"] = "True"

    engine = create_engine(fictional_profile)

    with pytest.raises(PermissionError):
        engine.build_personalized_prompt()


def test_private_information_excluded(
    fictional_profile, create_engine
):
    fictional_profile["private_notes"] = "CONFIDENTIAL_TEST"

    engine = create_engine(fictional_profile)
    prompt = engine.build_personalized_prompt()

    assert "CONFIDENTIAL_TEST" not in prompt
