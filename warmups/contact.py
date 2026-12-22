"""The record the extractor returns: five fields, each a string or null."""

from pydantic import BaseModel, ConfigDict


class Contact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None
    title: str | None
    company: str | None
    email: str | None
    phone: str | None
