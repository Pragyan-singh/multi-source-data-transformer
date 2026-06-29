import csv
import json
import hashlib
from typing import List, Dict, Any
from models import CanonicalCandidateProfile, ProvenanceTrackedString, FieldProvenance, LocationSchema

def generate_deterministic_id(email: str) -> str:
    """Creates a unique hash key per candidate based on their email to handle future entity resolution."""
    return hashlib.sha256(email.strip().lower().encode('utf-8')).hexdigest()[:16]

# ==========================================
# 1. Structured Source: Recruiter CSV Parser
# ==========================================
def parse_recruiter_csv(file_path: str) -> List[CanonicalCandidateProfile]:
    profiles = []
    
    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            primary_email = row.get("email", "").strip().lower()
            if not primary_email:
                continue # Skip records missing unique lookup anchors
                
            c_id = generate_deterministic_id(primary_email)
            
            # Setup fields with Provenance
            prov = FieldProvenance(source="Recruiter CSV", method="exact_match", confidence=0.90)
            tracked_name = ProvenanceTrackedString(value=row.get("name", "Unknown"), provenance=prov)
            
            # Utilize our Step 2 Normalizers
            from normalizers import normalize_phone, normalize_location, normalize_skill
            
            phone = normalize_phone(row.get("phone"))
            loc_dict = normalize_location(row.get("location"))
            
            skills_raw = row.get("skills", "").split(",")
            clean_skills = [normalize_skill(s) for s in skills_raw if s.strip()]

            profile = CanonicalCandidateProfile(
                candidate_id=c_id,
                full_name=tracked_name,
                emails=[primary_email],
                phones=[phone] if phone else [],
                location=LocationSchema(**loc_dict) if loc_dict else None,
                skills=clean_skills,
                overall_confidence=0.90,
                raw_source_log=[file_path]
            )
            profiles.append(profile)
            
    return profiles

# ============================================
# 2. Unstructured Source: ATS JSON Blob Parser
# ============================================
def parse_ats_json(file_path: str) -> List[CanonicalCandidateProfile]:
    profiles = []
    
    with open(file_path, mode='r', encoding='utf-8') as f:
        data = json.load(f)
        # Assuming the JSON contains a list of semi-structured profiles
        raw_candidates = data.get("candidates", []) if isinstance(data, dict) else data
        
        for item in raw_candidates:
            # Secure handling of potential root configurations
            blob = item.get("profile_fields", item)
            
            email = blob.get("primary_email") or blob.get("email")
            if not email:
                continue
                
            c_id = generate_deterministic_id(email)
            
            prov = FieldProvenance(source="ATS JSON Blob", method="regex_extraction", confidence=0.75)
            tracked_name = ProvenanceTrackedString(value=blob.get("full_name", "Unknown"), provenance=prov)
            
            from normalizers import normalize_phone, normalize_location, normalize_skill
            
            phone = normalize_phone(blob.get("contact_number"))
            loc_dict = normalize_location(blob.get("address_summary"))
            
            # --- SKILLS ACQUISITION FIX ---
            # Explicitly match key options from fallback data trees
            skills_raw = []
            if "tags" in blob:
                skills_raw = blob["tags"]
            elif "skills" in blob:
                skills_raw = blob["skills"]
                
            clean_skills = [normalize_skill(s) for s in skills_raw if s]

            profile = CanonicalCandidateProfile(
                candidate_id=c_id,
                full_name=tracked_name,
                emails=[email.strip().lower()],
                phones=[phone] if phone else [],
                location=LocationSchema(**loc_dict) if loc_dict else None,
                skills=clean_skills,
                overall_confidence=0.75,
                raw_source_log=[file_path]
            )
            profiles.append(profile)
            
    return profiles
