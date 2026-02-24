from sqlmodel import Session, select,func
from fastapi import FastAPI, HTTPException
from database import engine, init_db
from typing import List
from pydantic import BaseModel
from datetime import datetime
from models import PartiesDB,PartiesCreate,RegionCreate,RegionsDB,ConstituenciesDB,CandidatesCreate,CandidatesDB,VotersDB,VoterCreate,BallotsCreate,BallotsDB

init_db()
app = FastAPI()

# POST สร้างพรรคทีละพรรค
@app.post("/Party/")
async def create_parties(party: PartiesCreate):
    with Session(engine) as s:
        new_party = PartiesDB(**party.model_dump())
        s.add(new_party)
        s.commit()
        s.refresh(new_party)
    return new_party

# POST หลายพรรค 
@app.post("/Parties/")
async def create_parties(parties: List[PartiesCreate]):
    new_parties = []
    with Session(engine) as s:
        for p in parties:
            new_p = PartiesDB(**p.model_dump())
            s.add(new_p)
            new_parties.append(new_p)

        s.commit()

        for p in new_parties:
            s.refresh(p)

    return new_parties

# GET ทุกพรรค 
@app.get("/Parties/")
async def get_parties():
    with Session(engine) as s:
        parties = s.exec(select(PartiesDB)).all()
        return parties
    
#POST Region หลาย Region
@app.post("/Regions/")
async def create_region(region: List[RegionCreate]):
    new_region = []
    with Session(engine) as s:
        for r in region:
            new_r = RegionsDB(**r.model_dump())
            s.add(new_r)
            new_region.append(new_r)

        s.commit()

        for rg in new_region:
            s.refresh(rg)

    return new_region

# GET ทุก Region
@app.get("/Regions/")
async def get_region():
    with Session(engine) as s:
        regions = s.exec(select(RegionsDB)).all()
        return regions

#POST Constituencies หลายเขต
@app.post("/Constituencies/")
async def create_constituencies(constituencies: List[ConstituenciesDB]):
    new_constituencies = []
    with Session(engine) as s:
        for co in constituencies:
            new_co = ConstituenciesDB(**co.model_dump())
            s.add(new_co)
            new_constituencies.append(new_co)

        s.commit()

        for con in new_constituencies:
            s.refresh(con)

    return new_constituencies

#GET Constituencies มาดูทุกเขต 
@app.get("/Constituencies/")
async def get_constituencies():
    with Session(engine) as s:
        constituencies = s.exec(select(ConstituenciesDB)).all()
        return constituencies
    

# POST Candidate หลายคน
@app.post("/Candidate/")
async def create_candidate(candidate: CandidatesCreate):
    with Session(engine) as s:
        new_candidate = CandidatesDB(**candidate.model_dump())
        s.add(new_candidate)
        s.commit()
        s.refresh(new_candidate)
    return new_candidate

# GET Candidate 
@app.get("/Candidate")
async def get_candidate():
    with Session(engine) as s:
        candidate = s.exec(select(CandidatesDB)).all()
        return candidate
    
# GET Candidate with Detail 
@app.get("/CandidatesWithDetail/")
def get_candidates_with_details():
    with Session(engine) as s:
        statement = (
            select( 
                # Candidate info
                CandidatesDB.candidate_id,
                CandidatesDB.full_name,
                CandidatesDB.candidate_number,

                #Party info
                PartiesDB.party_id,
                PartiesDB.party_name,

                #Region info
                RegionsDB.region_id,
                RegionsDB.name_th,

                #Constituencies info
                ConstituenciesDB.const_id,
                ConstituenciesDB.const_number,
            )
            .join(PartiesDB, CandidatesDB.party_id == PartiesDB.party_id) 
            .join(ConstituenciesDB, CandidatesDB.const_id == ConstituenciesDB.const_id)
            .join(RegionsDB, ConstituenciesDB.region_id == RegionsDB.region_id)
        )

        results = s.exec(statement).all()

        # แสดง Output
        response = []
        for r in results:
            response.append({
                "candidate_id": r.candidate_id,
                "ชื่อแคนดิเดต": r.full_name,
                "เบอร์เลือกตั้ง": r.candidate_number,
                "พรรค": {
                    "party_id": r.party_id,
                    "party_name": r.party_name
                },
                "เขตเลือกตั้ง": {
                    "const_id": r.const_id,
                    "เขตที่": r.const_number,
                },
                "ภูมิภาค": {
                        "region_id": r.region_id,
                        "ภาค": r.name_th
                }
            })

        return response
    
# GET Candidate with Detail (ทีละคน)
@app.get("/CandidatesWithDetail/{candidate_id}")
def get_candidate_with_detail(candidate_id: int):
    with Session(engine) as s:
        statement = (
            select(
                # Candidate info
                CandidatesDB.candidate_id,
                CandidatesDB.full_name,
                CandidatesDB.candidate_number,

                # Party info
                PartiesDB.party_id,
                PartiesDB.party_name,

                # Region info
                RegionsDB.region_id,
                RegionsDB.name_th,

                # Constituency info
                ConstituenciesDB.const_id,
                ConstituenciesDB.const_number,
            )
            .join(PartiesDB, CandidatesDB.party_id == PartiesDB.party_id)
            .join(ConstituenciesDB, CandidatesDB.const_id == ConstituenciesDB.const_id)
            .join(RegionsDB, ConstituenciesDB.region_id == RegionsDB.region_id)
            .where(CandidatesDB.candidate_id == candidate_id)  #ต้องเท่ากัน
        )

        result = s.exec(statement).first()

        if not result:
            raise HTTPException(status_code=404, detail="Candidate not found")

        return {
            "candidate_id": result.candidate_id,
            "ชื่อแคนดิเดต": result.full_name,
            "เบอร์เลือกตั้ง": result.candidate_number,
            "พรรค": {
                "party_id": result.party_id,
                "ชื่อพรรค": result.party_name
            },
            "เขตเลือกตั้ง": {
                "const_id": result.const_id,
                "เขตที่": result.const_number
            },
            "ภูมิภาค": {
                "region_id": result.region_id,
                "ภาค": result.name_th
            }
        }
    
    
#POST รายชื่อ Voters หลายคน 
@app.post("/Voters/")
async def create_voter(voter: List[VoterCreate]):
    new_voter= []
    with Session(engine) as s:
        for v in voter:
            new_v = VotersDB(**v.model_dump())
            s.add(new_v)
            new_voter.append(new_v)

        s.commit()

        for vo in new_voter:
            s.refresh(vo)

    return new_voter

#PATCH for update vote status
@app.patch("/Voters/{voter_id}/vote-status")
def patch_vote_status(voter_id: int, has_voted_const: int | None = None, has_voted_list: int | None = None):
    with Session(engine) as s:
        voter = s.get(VotersDB, voter_id)
        if not voter:
            raise HTTPException(status_code=404, detail="Voter not found")

        if has_voted_const is not None:
            voter.has_voted_const = has_voted_const

        if has_voted_list is not None:
            voter.has_voted_list = has_voted_list

        s.commit()
        s.refresh(voter)
        return voter

#GET Voter with vote status 
@app.get("/Voters/")
def get_voters_with_vote_status():
    with Session(engine) as s:
        statement = (
            select(
                #Voter info
                VotersDB.voter_id,
                VotersDB.citizen_id,
                VotersDB.full_name,
                VotersDB.has_voted_const,
                VotersDB.has_voted_list,

                #Region info
                RegionsDB.region_id,
                RegionsDB.name_th,

                #Constituencies info
                ConstituenciesDB.const_id,
                ConstituenciesDB.const_number,


            )
            .join(ConstituenciesDB, VotersDB.const_id == ConstituenciesDB.const_id)
            .join(RegionsDB, ConstituenciesDB.region_id == RegionsDB.region_id)
        )

        results = s.exec(statement).all()

        response = []
        for r in results:
            response.append({
                "voter_id": r.voter_id,
                "citizen_id": r.citizen_id,
                "ชื่อผู้มีสิทธิ์": r.full_name,
                "สถานะการลงคะแนน": {
                    "สส.แบบแบ่งเขต": "ลงแล้ว" if r.has_voted_const == 1 else "ยังไม่ลง",
                    "สส.แบบบัญชีรายชื่อ": "ลงแล้ว" if r.has_voted_list == 1 else "ยังไม่ลง"
                },
                "เขตเลือกตั้ง": {
                    "const_id": r.const_id,
                    "เขตที่": r.const_number
                },
                "ภูมิภาค": {
                    "region_id": r.region_id,
                    "ภาค": r.name_th
                }
            })
        return response

#GET voter ทีละคน
@app.get("/Voters/{voter_id}")
def get_voter_with_vote_status(voter_id: int):
    with Session(engine) as s:
        statement = (
            select(
                # Voter info
                VotersDB.voter_id,
                VotersDB.citizen_id,
                VotersDB.full_name,
                VotersDB.has_voted_const,
                VotersDB.has_voted_list,

                # Region info
                RegionsDB.region_id,
                RegionsDB.name_th,

                # Constituency info
                ConstituenciesDB.const_id,
                ConstituenciesDB.const_number,
            )
            .join(ConstituenciesDB, VotersDB.const_id == ConstituenciesDB.const_id)
            .join(RegionsDB, ConstituenciesDB.region_id == RegionsDB.region_id)
            .where(VotersDB.voter_id == voter_id)
        )

        r = s.exec(statement).first()

        if not r:
            raise HTTPException(status_code=404, detail="Voter not found")

        return {
            "voter_id": r.voter_id,
            "citizen_id": r.citizen_id,
            "ชื่อผู้มีสิทธิ์": r.full_name,
            "สถานะการลงคะแนน": {
                "สส.แบบแบ่งเขต": "ลงแล้ว" if r.has_voted_const == 1 else "ยังไม่ลง",
                "สส.แบบบัญชีรายชื่อ": "ลงแล้ว" if r.has_voted_list == 1 else "ยังไม่ลง"
            },
            "เขตเลือกตั้ง": {
                "const_id": r.const_id,
                "เขตที่": r.const_number
            },
            "ภูมิภาค": {
                "region_id": r.region_id,
                "ภาค": r.name_th
            }
        }

#POST Ballots รายชิ้น 
@app.post("/Ballots/")
def create_ballot(ballot: BallotsCreate):
    with Session(engine) as s:
        new_ballot = BallotsDB(**ballot.model_dump())
        s.add(new_ballot)
        s.commit()
        s.refresh(new_ballot)
        return new_ballot
    
# GET จำนวนผู้ลงคะแนนแยกตามเขต (Constituency-votes) ทุกเขต
@app.get("/Results/constituency-votes")
def count_constituency_votes(): #ฟังก์ชันนับผลโหวตของการเลือก สส.แบบแบ่งเขต
    with Session(engine) as s:
        statement = (
            select(
                BallotsDB.const_id,
                func.count(BallotsDB.ballot_id).label("total_votes_constituency") #นับจำวนผลโหวตแบบแบ่งเขต
            )
            .where(BallotsDB.vote_type == "Constituency")
            .group_by(BallotsDB.const_id)
        )

        results = s.exec(statement).all()
        
         #แสดง output 
        response = []
        for r in results:
            response.append({
                "const_id": r.const_id,
                "total_votes_constituency": r.total_votes_constituency
            })
        return response

# GET จำนวนผู้ลงคะแนนแยกตามเขต (Constituency-votes) ทีละเขต
@app.get("/Results/constituency-votes/{const_id}")
def count_constituency_votesby_const(const_id: int): #ฟังก์ชันนับผลโหวตของการเลือก สส.แบบแบ่งเขต
    with Session(engine) as s:
        statement = (
            select(
                BallotsDB.const_id,
                func.count(BallotsDB.ballot_id).label("total_votes_constituency") #นับจำวนผลโหวตแบบแบ่งเขต
            )
            .where(BallotsDB.vote_type == "Constituency")
            .where(BallotsDB.const_id == const_id)
            .group_by(BallotsDB.const_id)
        )

        results = s.exec(statement).all()

        #แสดง output
        response = []
        for r in results:
            response.append({
                "const_id": r.const_id,
                "total_votes_constituency": r.total_votes_constituency
            })
        return response

# GET จำนวนผู้ลงคะแนนแบบสส.Party list 
@app.get("/Results/partylist-votes")
def count_partylist_votes(): #ฟังก์ชันนับผลโหวตของการเลือก สส Partylist
    with Session(engine) as s:
        statement = (
            select(
                BallotsDB.const_id,
                func.count(BallotsDB.ballot_id).label("total_votes_partylist")
            )
            .where(BallotsDB.vote_type == "PartyList")
            .group_by(BallotsDB.const_id)
        )

        results = s.exec(statement).all()
        
        #แสดง output
        response = []
        for r in results:
            response.append({
                "const_id": r.const_id,
                "total_votes_partylist": r.total_votes_partylist
            })
        return response
    
# GET จำนวนผู้ลงคะแนนแบบสส.Party list แบบเลือกดูเขตทีละเขต
@app.get("/Results/partylist-votes/{const_id}")
def count_partylist_votes_by_const(const_id: int):
    with Session(engine) as s:
        statement = (
            select(
                BallotsDB.const_id,
                func.count(BallotsDB.ballot_id).label("total_votes_partylist")
            )
            .where(BallotsDB.vote_type == "PartyList")
            .where(BallotsDB.const_id == const_id)
            .group_by(BallotsDB.const_id)
        )

        results = s.exec(statement).all()
        
        #แสดง output 
        response = []
        for r in results:
            response.append({
                "const_id": r.const_id,
                "total_votes_partylist": r.total_votes_partylist            
            })
        return response
    
# GET ผลการเลือกตั้งของสส.แบบแบ่งเขตทั้งหมด
@app.get("/Results/constituency/overall")
def constituency_overall_results():
    with Session(engine) as s:
        results = s.exec(
            select(
                #Candidate info
                CandidatesDB.candidate_id,
                CandidatesDB.full_name,

                #Region info
                RegionsDB.name_th,

                #constituency info
                ConstituenciesDB.const_number,

                func.count(BallotsDB.ballot_id).label("total_votes")
            )
            .join(ConstituenciesDB, CandidatesDB.const_id == ConstituenciesDB.const_id)
            .join(RegionsDB, ConstituenciesDB.region_id == RegionsDB.region_id)
            .outerjoin(
                BallotsDB,(BallotsDB.candidate_id == CandidatesDB.candidate_id)&(BallotsDB.vote_type == "Constituency")
            )
            .group_by(
                CandidatesDB.candidate_id,
                CandidatesDB.full_name,
                ConstituenciesDB.const_number,
                RegionsDB.name_th
            )
            .order_by(func.count(BallotsDB.ballot_id).desc()) #เรียงจากมากไปน้อย
        ).all()

    #แสดง Output
    response = []
    for r in results:
        response.append({
            "candidate_id": r.candidate_id,
            "ชื่อแคนดิเดต": r.full_name,
            "ภาค": r.name_th,
            "เขตเลือกตั้ง": r.const_number,
            "total_votes": r.total_votes
        })
    return response

# GET ผลการเลือกตั้งของสส.แบบแบ่งเขตทีละเขต
@app.get("/Results/constituency/by-const/{const_id}")
def constituency_results_by_const(const_id: int):
    with Session(engine) as s:
        results = s.exec(
            select(
                #Candidate info
                CandidatesDB.candidate_id,
                CandidatesDB.full_name,

                #Region info
                RegionsDB.name_th,
                
                #Constituency info
                ConstituenciesDB.const_number,

                func.count(BallotsDB.ballot_id).label("total_votes")
            )
            .join(ConstituenciesDB, CandidatesDB.const_id == ConstituenciesDB.const_id)
            .join(RegionsDB, ConstituenciesDB.region_id == RegionsDB.region_id)

            # Left Join Ballots
            .outerjoin(
                BallotsDB,(BallotsDB.candidate_id == CandidatesDB.candidate_id)&(BallotsDB.vote_type == "Constituency")
            )

            .where(CandidatesDB.const_id == const_id)

            .group_by(
                CandidatesDB.candidate_id,
                CandidatesDB.full_name,
                RegionsDB.name_th,
                ConstituenciesDB.const_number
            )
            .order_by(func.count(BallotsDB.ballot_id).desc()) #เรียงจากมากไปน้อย
        ).all()

    #แสดง output 
    response = []
    for r in results:
        response.append({
            "candidate_id": r.candidate_id,
            "ชื่อแคนดิเดต": r.full_name,
            "ภาค": r.name_th,
            "เขตเลือกตั้ง": r.const_number,
            "total_votes": r.total_votes            
        })
    return response

#GET ผลการแบบPartyListทั้งหมด 
@app.get("/Results/partylist/overall")
def partylist_overall_results():
    with Session(engine) as s:
        results = s.exec(
            select(
                #Parties info
                PartiesDB.party_id,
                PartiesDB.party_name,
                func.count(BallotsDB.ballot_id).label("total_votes")
            )
            # 
            .outerjoin(
                BallotsDB,(BallotsDB.party_id == PartiesDB.party_id)&(BallotsDB.vote_type == "PartyList")
            )
            .group_by(
                PartiesDB.party_id,
                PartiesDB.party_name
            )
            .order_by(func.count(BallotsDB.ballot_id).desc())
        ).all()

    #แสดง output 
    response = []
    for r in results:
        response.append({
            "party_id": r.party_id,
            "ชื่อพรรค": r.party_name,
            "total_votes": r.total_votes 
        })
    return response

#GET ผลการเลือกตั้งแบบPartyListแบบดูตามเขต
@app.get("/Results/partylist/by-const/{const_id}")
def partylist_results_by_const(const_id: int):
    with Session(engine) as s:
        results = s.exec(
            select(
                PartiesDB.party_id,
                PartiesDB.party_name,
                func.count(BallotsDB.ballot_id).label("total_votes")
            )

            .outerjoin(
                BallotsDB,(BallotsDB.party_id == PartiesDB.party_id)&(BallotsDB.vote_type == "PartyList")&(BallotsDB.const_id == const_id)
            )
            .group_by(
                PartiesDB.party_id,
                PartiesDB.party_name
            )
            .order_by(func.count(BallotsDB.ballot_id).desc())
        ).all()

    #แสดง output 
    response = []
    for r in results:
        response.append({
            "const_id": const_id,
            "party_id": r.party_id,
            "ชื่อพรรค": r.party_name,
            "total_votes": r.total_votes            
        })
    return response