from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr, validator

# ==========================================
# 1. Provenance & Metadata Sub-Models
# ==========================================

class FieldProvenance(BaseModel):
    source: str          # e.g., "Recruiter CSV", "LinkedIn API", "Resume PDF"
    method: str          # e.g., "exact_match", "regex_extraction", "llm_parsed"
    confidence: float    # Normalized value between 0.0 and 1.0

class ProvenanceTrackedString(BaseModel):
    value: str
    provenance: FieldProvenance

# ==========================================
# 2. Complex Canonical Fields
# ==========================================

class LocationSchema(BaseModel):
    city: Optional[str] = None
    region: Optional[str] = None
    country: str = Field(description="ISO-3166 alpha-2 format code, e.g., US, IN")

class ExperienceSchema(BaseModel):
    company: str
    title: str
    start_date: str      # Mandated format: YYYY-MM
    end_date: Optional[str] = None  # YYYY-MM or null
    summary: Optional[str] = None

class EducationSchema(BaseModel):
    institution: str
    degree: Optional[str] = None
    field: Optional[str] = None
    end_year: Optional[int] = None

# ==========================================
# 3. Complete Canonical Profile (Internal Truth)
# ==========================================

class CanonicalCandidateProfile(BaseModel):
    candidate_id: str = Field(description="Deterministic hash based on unique identifiers")
    
    # We track provenance explicitly on high-stakes core fields
    full_name: ProvenanceTrackedString
    emails: List[str] = Field(default_factory=list, description="Unique, normalized, lowerecased emails")
    phones: List[str] = Field(default_factory=list, description="Unique E.164 formatted phone numbers")
    
    location: Optional[LocationSchema] = None
    links: Dict[str, str] = Field(default_factory=dict, description="Platform to URL map, e.g. {'github': '...'}")
    headline: Optional[str] = None
    years_experience: Optional[float] = 0.0
    
    skills: List[str] = Field(default_factory=list, description="Deduplicated canonical skill names")
    experience: List[ExperienceSchema] = Field(default_factory=list)
    education: List[EducationSchema] = Field(default_factory=list)
    
    # Global lineage metadata
    overall_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    raw_source_log: List[str] = Field(default_factory=list, description="List of all source files contributing to this profile")
