import ipaddress
import uuid
from datetime import datetime
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

# ── Literals ──────────────────────────────────────────────────────────────────

AssetStatus = Literal["active", "inactive", "maintenance", "decommissioned"]
IPAddressStatus = Literal["available", "allocated", "reserved", "deprecated"]


# ── Validators ────────────────────────────────────────────────────────────────

def _validate_cidr(v: str) -> str:
    ipaddress.ip_network(v, strict=False)
    return v


def _validate_ip(v: str) -> str:
    ipaddress.ip_address(v)
    return v


# ── Site ──────────────────────────────────────────────────────────────────────

class SiteCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    location: str | None = Field(default=None, max_length=500)
    description: str | None = None


class SiteUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    location: str | None = Field(default=None, max_length=500)
    description: str | None = None


class SiteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    name: str
    location: str | None
    description: str | None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


# ── AssetType ─────────────────────────────────────────────────────────────────

class AssetTypeCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    icon: str | None = Field(default=None, max_length=100)
    attributes_schema: dict[str, Any] = Field(default_factory=dict)


class AssetTypeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    icon: str | None = Field(default=None, max_length=100)
    attributes_schema: dict[str, Any] | None = None


class AssetTypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    name: str
    icon: str | None
    attributes_schema: dict[str, Any]
    created_at: datetime
    updated_at: datetime


# ── Asset ─────────────────────────────────────────────────────────────────────

class AssetCreate(BaseModel):
    asset_type_id: uuid.UUID
    site_id: uuid.UUID | None = None
    name: str = Field(min_length=1, max_length=255)
    status: AssetStatus = "active"
    attributes: dict[str, Any] = Field(default_factory=dict)


class AssetUpdate(BaseModel):
    asset_type_id: uuid.UUID | None = None
    site_id: uuid.UUID | None = None
    name: str | None = Field(default=None, min_length=1, max_length=255)
    status: AssetStatus | None = None
    attributes: dict[str, Any] | None = None


class AssetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    asset_type_id: uuid.UUID
    site_id: uuid.UUID | None
    name: str
    status: str
    attributes: dict[str, Any]
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


# ── Interface ─────────────────────────────────────────────────────────────────

class InterfaceCreate(BaseModel):
    asset_id: uuid.UUID
    name: str = Field(min_length=1, max_length=100)
    mac_address: str | None = Field(default=None, pattern=r"^([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}$")
    description: str | None = None


class InterfaceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    mac_address: str | None = Field(default=None, pattern=r"^([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}$")
    description: str | None = None


class InterfaceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    asset_id: uuid.UUID
    name: str
    mac_address: str | None
    description: str | None
    created_at: datetime
    updated_at: datetime


# ── Subnet ────────────────────────────────────────────────────────────────────

class SubnetCreate(BaseModel):
    cidr: Annotated[str, Field(min_length=1)]
    site_id: uuid.UUID | None = None
    name: str | None = Field(default=None, max_length=255)
    description: str | None = None
    vlan_id: int | None = Field(default=None, ge=1, le=4094)

    @field_validator("cidr")
    @classmethod
    def validate_cidr(cls, v: str) -> str:
        return _validate_cidr(v)


class SubnetUpdate(BaseModel):
    site_id: uuid.UUID | None = None
    name: str | None = Field(default=None, max_length=255)
    description: str | None = None
    vlan_id: int | None = Field(default=None, ge=1, le=4094)


class SubnetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    site_id: uuid.UUID | None
    cidr: str
    name: str | None
    description: str | None
    vlan_id: int | None
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None


# ── IPAddress ─────────────────────────────────────────────────────────────────

class IPAddressCreate(BaseModel):
    address: Annotated[str, Field(min_length=1)]
    subnet_id: uuid.UUID | None = None
    interface_id: uuid.UUID | None = None
    dns_name: str | None = Field(default=None, max_length=255)
    status: IPAddressStatus = "allocated"

    @field_validator("address")
    @classmethod
    def validate_address(cls, v: str) -> str:
        return _validate_ip(v)


class IPAddressUpdate(BaseModel):
    subnet_id: uuid.UUID | None = None
    interface_id: uuid.UUID | None = None
    dns_name: str | None = Field(default=None, max_length=255)
    status: IPAddressStatus | None = None


class IPAddressResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    subnet_id: uuid.UUID | None
    interface_id: uuid.UUID | None
    address: str
    dns_name: str | None
    status: str
    created_at: datetime
    updated_at: datetime
