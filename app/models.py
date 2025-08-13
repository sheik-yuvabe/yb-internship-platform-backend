import uuid
from typing import List, Optional
from sqlmodel import Field, SQLModel, Relationship


class User(SQLModel, table=True):
    """
    Represents a user in the system.
    This model serves as the base for both interns and AV units.
    """
    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(unique=True, index=True)
    hashed_password: str
    is_active: bool = Field(default=True)
    is_av_unit: bool = Field(default=False)


class AVUnit(SQLModel, table=True):
    """
    Represents an Auroville (AV) Unit in the system.
    This links to a user account and holds AV-specific information.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", unique=True)
    name: str = Field(index=True)
    contact_person: str
    description: Optional[str] = None
    website: Optional[str] = None


class InternProfile(SQLModel, table=True):
    """
    Represents the profile details for an intern.
    It has a one-to-one relationship with the User table.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", unique=True)
    full_name: str
    phone_number: Optional[str] = None
    education: Optional[str] = None
    skills: Optional[str] = None
    resume_url: Optional[str] = None

    # Relationship to applications
    applications: List["Application"] = Relationship(back_populates="intern_profile")


class Internship(SQLModel, table=True):
    """
    Represents an internship opportunity posted by an AV Unit.
    It has a foreign key linking it to the AVUnit that posted it.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    av_unit_id: int = Field(foreign_key="avunit.id")
    title: str
    description: str
    skills_required: str
    stipend: Optional[int] = None
    location: str

    # Relationship to applications
    applications: List["Application"] = Relationship(back_populates="internship")


class Application(SQLModel, table=True):
    """
    Represents an application made by an intern for an internship.
    It links an InternProfile to an Internship.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    intern_profile_id: int = Field(foreign_key="internprofile.id")
    internship_id: int = Field(foreign_key="internship.id")
    status: str = Field(default="Applied")
    
    # Relationships to the parent models
    intern_profile: "InternProfile" = Relationship(back_populates="applications")
    internship: "Internship" = Relationship(back_populates="applications")


