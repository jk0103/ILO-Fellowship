"""Create a ready-to-use account, as an admin or a plain user. Run by hand.

Makes the Firebase sign-in, the Firestore profile and the username in one go,
so the account can log in straight away at /login with its email and password.
The password is typed at a hidden prompt; it is never an argument, so it does
not end up in shell history.

    python3 Tools/create_account.py user  student@example.com  ilo_student
    python3 Tools/create_account.py admin teacher@example.com  ilo_admin

On first login the account is asked the "about you" questions and offered the
level test, like any new sign-up.
"""

import _root  # noqa: F401  (the app's modules live one folder up)
import argparse
import getpass
import sys

from firebase_admin import auth as fb_auth

import firestore_db as store

MIN_PASSWORD = 8   # what the sign-up form asks for


def read_password():
    first = getpass.getpass("Password (hidden, at least %d characters): "
                            % MIN_PASSWORD)
    if len(first) < MIN_PASSWORD:
        sys.exit("Too short: at least %d characters." % MIN_PASSWORD)
    if getpass.getpass("Same password again: ") != first:
        sys.exit("The two passwords did not match. Nothing was created.")
    return first


def main(argv=None, password=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("role", choices=store.ROLES)
    parser.add_argument("email")
    parser.add_argument("username")
    args = parser.parse_args(argv)

    email = args.email.strip().lower()
    if not store.is_valid_username(args.username):
        sys.exit("Username must be 3-20 characters: letters, numbers, "
                 "underscores.")

    store.ensure_app()
    if store.username_taken(args.username):
        sys.exit("The username %s is already taken." % args.username)
    try:
        fb_auth.get_user_by_email(email)
        sys.exit("%s already has an account. To change its role, use "
                 "set_role.py." % email)
    except fb_auth.UserNotFoundError:
        pass

    password = password if password is not None else read_password()
    user = fb_auth.create_user(email=email, password=password,
                               display_name=args.username)
    try:
        profile, _ = store.ensure_profile(
            user.uid, email=email, display_name=args.username,
            provider="password", providers=["password"],
            desired_username=args.username)
        store.set_role(user.uid, args.role)
    except Exception:
        fb_auth.delete_user(user.uid)   # no half-made accounts
        raise

    profile = store.get_profile(user.uid)
    print("Created %s: log in with %s, username %s."
          % (profile["role"], email, profile["username"]))
    return user.uid


if __name__ == "__main__":
    main()
