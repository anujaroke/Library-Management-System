from fastapi import APIRouter, HTTPException, Depends, status
from typing import List, Optional
from app.schemas.members import Member, MemberCreate, MemberUpdate
from app.models.members_model import get_all_members, get_member_by_id, create_member, update_member, deactivate_member
from app.api.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=List[Member])
def read_members(keyword: Optional[str] = None):
    return get_all_members(keyword)

@router.get("/{member_id}", response_model=Member)
def read_member(member_id: int):
    member = get_member_by_id(member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    return member

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
def add_member(member: MemberCreate, current_user: dict = Depends(get_current_user)):
    member_id = create_member(member)
    if not member_id:
        raise HTTPException(status_code=400, detail="Member with this email already exists")
    return {"id": member_id, "message": "Member registered successfully"}

@router.put("/{member_id}")
def update_member_details(member_id: int, member: MemberUpdate, current_user: dict = Depends(get_current_user)):
    if update_member(member_id, member):
        return {"message": "Member updated successfully"}
    raise HTTPException(status_code=404, detail="Member not found")

@router.delete("/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_member_account(member_id: int, current_user: dict = Depends(get_current_user)):
    # Import delete_member here or at top
    from app.models.members_model import delete_member
    if not delete_member(member_id):
         raise HTTPException(status_code=404, detail="Member not found")
    return

@router.patch("/{member_id}/deactivate")
def deactivate_member_account(member_id: int, current_user: dict = Depends(get_current_user)):
    if deactivate_member(member_id):
        return {"message": "Member deactivated successfully"}
    raise HTTPException(status_code=404, detail="Member not found")
