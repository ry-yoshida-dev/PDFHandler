from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class EncryptionSettings:
    """
    Passwords and permissions of a file, which is encrypted with 256-bit AES.

    Permissions are only a request to the program that shows the file: whoever can open it can
    technically read everything.

    Attributes
    ----------
    owner_password : str
        Password that allows everything, not empty and different from ``user_password``.
    user_password : str
        Password needed to open the file. Empty lets everyone open it.
    is_printing_allowed : bool
        Whether users may print.
    is_copying_allowed : bool
        Whether users may copy text and images.
    is_editing_allowed : bool
        Whether users may change pages, annotations and form fields.
    """

    owner_password: str = field(repr=False)
    user_password: str = field(default="", repr=False)
    is_printing_allowed: bool = True
    is_copying_allowed: bool = True
    is_editing_allowed: bool = True

    def __post_init__(self) -> None:
        if not self.owner_password:
            raise ValueError("owner_password must not be empty")
        if self.owner_password == self.user_password:
            raise ValueError("owner_password must differ from user_password")
