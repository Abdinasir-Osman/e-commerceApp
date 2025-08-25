from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from Models.models import Address, User
from Schemas.schemas import AddressCreate, AddressUpdate, AddressResponse
from Controllers.auth import get_current_active_user
from Utilities.utils import validate_phone_number, format_phone_number

router = APIRouter(prefix="/addresses", tags=["Addresses"])

@router.get("/", response_model=List[AddressResponse])
def get_addresses(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's addresses"""
    addresses = db.query(Address).filter(Address.user_id == current_user.id).all()
    return addresses

@router.get("/{address_id}", response_model=AddressResponse)
def get_address(
    address_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific address"""
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == current_user.id
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")
    
    return address

@router.post("/", response_model=AddressResponse)
def create_address(
    address_data: AddressCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new address"""
    # Validate phone number
    if not validate_phone_number(address_data.phone):
        raise HTTPException(status_code=400, detail="Invalid phone number format")
    
    # Format phone number
    formatted_phone = format_phone_number(address_data.phone)
    
    # If this is the first address, make it default
    existing_addresses = db.query(Address).filter(Address.user_id == current_user.id).count()
    is_default = existing_addresses == 0 or address_data.is_default
    
    # If setting as default, unset other defaults
    if is_default:
        db.query(Address).filter(Address.user_id == current_user.id).update({"is_default": False})
    
    address = Address(
        user_id=current_user.id,
        full_name=address_data.full_name,
        phone=formatted_phone,
        region=address_data.region,
        district=address_data.district,
        street=address_data.street,
        notes=address_data.notes,
        is_default=is_default
    )
    
    db.add(address)
    db.commit()
    db.refresh(address)
    return address

@router.put("/{address_id}", response_model=AddressResponse)
def update_address(
    address_id: int,
    address_update: AddressUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update an address"""
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == current_user.id
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")
    
    # Update fields
    if address_update.full_name is not None:
        address.full_name = address_update.full_name
    
    if address_update.phone is not None:
        if not validate_phone_number(address_update.phone):
            raise HTTPException(status_code=400, detail="Invalid phone number format")
        address.phone = format_phone_number(address_update.phone)
    
    if address_update.region is not None:
        address.region = address_update.region
    
    if address_update.district is not None:
        address.district = address_update.district
    
    if address_update.street is not None:
        address.street = address_update.street
    
    if address_update.notes is not None:
        address.notes = address_update.notes
    
    if address_update.is_default is not None:
        # If setting as default, unset other defaults
        if address_update.is_default:
            db.query(Address).filter(
                Address.user_id == current_user.id,
                Address.id != address_id
            ).update({"is_default": False})
        address.is_default = address_update.is_default
    
    db.commit()
    db.refresh(address)
    return address

@router.delete("/{address_id}")
def delete_address(
    address_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete an address"""
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == current_user.id
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")
    
    # Don't allow deletion of the only address
    address_count = db.query(Address).filter(Address.user_id == current_user.id).count()
    if address_count == 1:
        raise HTTPException(status_code=400, detail="Cannot delete the only address")
    
    # If deleting default address, make another address default
    if address.is_default:
        other_address = db.query(Address).filter(
            Address.user_id == current_user.id,
            Address.id != address_id
        ).first()
        if other_address:
            other_address.is_default = True
    
    db.delete(address)
    db.commit()
    return {"message": "Address deleted successfully"}

@router.post("/{address_id}/set-default")
def set_default_address(
    address_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Set an address as default"""
    address = db.query(Address).filter(
        Address.id == address_id,
        Address.user_id == current_user.id
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="Address not found")
    
    # Unset other defaults
    db.query(Address).filter(
        Address.user_id == current_user.id
    ).update({"is_default": False})
    
    # Set this address as default
    address.is_default = True
    db.commit()
    
    return {"message": "Default address updated successfully"}

@router.get("/default", response_model=AddressResponse)
def get_default_address(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user's default address"""
    address = db.query(Address).filter(
        Address.user_id == current_user.id,
        Address.is_default == True
    ).first()
    
    if not address:
        raise HTTPException(status_code=404, detail="No default address found")
    
    return address




