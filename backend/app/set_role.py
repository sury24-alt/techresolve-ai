"""Changes a user's role. Needed once, to create the first admin. Run from backend/:

python -m app.set_role someone@example.com admin
"""

import argparse
import sys
from typing import get_args

from sqlalchemy.orm import Session

from app.database.session import engine
from app.schemas.users import Role
from app.services.users import find_by_email

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("email")
    parser.add_argument("role", choices=get_args(Role))
    arguments = parser.parse_args()

    with Session(engine) as session:
        user = find_by_email(session, arguments.email)
        if user is None:
            sys.exit("No account has this email. Register it first.")
        user.role = arguments.role
        session.commit()
    print(f"{arguments.email} is now {arguments.role}")
