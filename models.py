from pydantic import BaseModel
from sqlmodel import Field, SQLModel
from typing import List
from datetime import datetime

#SQLModel
class RegionsDB(SQLModel,table=True):
    region_id: int | None = Field(default=None,primary_key=True)
    name_th: str = Field(unique=True)
    total_population: int =Field(default=0)

class ConstituenciesDB(SQLModel,table=True): 
    const_id: int | None = Field(default=None,primary_key=True)
    region_id: int | None
    const_number: int | None
    total_eligible_voters: int =Field(default=0)
    
class PartiesDB(SQLModel,table=True):
    party_id: int | None = Field(default=None,primary_key=True)
    party_name: str = Field(unique=True)
    party_leader: str | None = None
    party_logo_url: str | None = None

class CandidatesDB(SQLModel,table=True):
    candidate_id: int | None = Field(default=None,primary_key=True)
    const_id: int 
    party_id: int
    candidate_number: int
    full_name: str

class VotersDB(SQLModel,table=True):
    voter_id: int | None = Field(default=None,primary_key=True)
    citizen_id: str = Field(unique=True)
    full_name: str 
    const_id: int
    has_voted_const: int =Field(default=0)
    has_voted_list: int =Field(default=0)

class BallotsDB(SQLModel,table=True):
    ballot_id: int | None = Field(default=None,primary_key=True)
    const_id: int
    candidate_id: int | None = None
    party_id: int | None = None
    vote_type: str
    voted_at: datetime = Field(default_factory=datetime.utcnow)

#BaseModel
class PartiesCreate(BaseModel):
    party_name: str
    party_leader: str
    party_logo_url: str

class PartiesOut(BaseModel):
    party_id: int 
    party_name: str
    party_leader: str
    party_logo_url: str

class CandidatesCreate(BaseModel):
    const_id: int 
    party_id: int
    candidate_number: int
    full_name: str

class RegionCreate(BaseModel):
    name_th: str
    total_population: int =0

class ConstituenciesCreate(BaseModel):
    region_id: int
    const_number: int
    total_eligible_voters: int = 0

class VoterCreate(BaseModel):
    citizen_id: str 
    full_name: str 
    const_id: int
    has_voted_const: int =0
    has_voted_list: int =0

class BallotsCreate(BaseModel):
    const_id: int
    candidate_id: int = None
    party_id: int = None
    vote_type: str