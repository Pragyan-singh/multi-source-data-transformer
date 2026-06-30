import pytest
from pydantic import ValidationError
from models import (
    CanonicalCandidateProfile, 
    ProvenanceTrackedString, 
    FieldProvenance, 
    LocationSchema
)

def test_valid_canonical_profile():
    provenance = FieldProvenance(source="Recruiter CSV", method="exact_match", confidence=0.95)
    tracked_name = ProvenanceTrackedString(value="Alex Rivera", provenance=provenance)
    
    location_data = LocationSchema(city="San Francisco", region="CA", country="US")

    profile = CanonicalCandidateProfile(
        candidate_id="hash_12345",
        full_name=tracked_name,
        emails=["alex.rivera@example.com"],
        phones=["+14155552671"],
        location=location_data,
        skills=["python", "data engineering"],
        overall_confidence=0.95
    )

    assert profile.candidate_id == "hash_12345"
    assert profile.full_name.value == "Alex Rivera"
    assert profile.full_name.provenance.source == "Recruiter CSV"
    assert profile.location.country == "US"
    assert "python" in profile.skills



def test_profile_validation_missing_required_fields():

    with pytest.raises(ValidationError) as exc_info:
        CanonicalCandidateProfile(
            emails=["missing.name@example.com"]
        )
    
    errors = exc_info.value.errors()
    missing_fields = [err["loc"][0] for err in errors]
    assert "candidate_id" in missing_fields
    assert "full_name" in missing_fields


def test_profile_default_null_values():
    provenance = FieldProvenance(source="Resume PDF", method="regex", confidence=0.8)
    tracked_name = ProvenanceTrackedString(value="Jordan Lee", provenance=provenance)

    profile = CanonicalCandidateProfile(
        candidate_id="hash_67890",
        full_name=tracked_name
    )

    assert profile.headline is None
    assert profile.location is None
    assert profile.years_experience == 0.0
    assert profile.skills == []
    assert profile.experience == []
