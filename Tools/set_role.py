"""Make an account an admin, or a plain user again. Run by hand, server-side.

Writes users/{uid}.role through the Admin SDK, which is the only thing that
can: firestore.rules refuses every client write and no route accepts a role.
The account must have signed in at least once, so that its profile exists.

    python3 Tools/set_role.py admin someone@example.com
    python3 Tools/set_role.py user  someone@example.com
    python3 Tools/set_role.py show  someone@example.com

The change takes effect on the account's next page load; no new sign-in needed.
"""

import _root  # noqa: F401  (the app's modules live one folder up)
import argparse
import sys

from firebase_admin import auth as fb_auth

import firestore_db as store


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("action", choices=["admin", "user", "show"])
    parser.add_argument("email")
    args = parser.parse_args(argv)

    store.ensure_app()
    try:
        uid = fb_auth.get_user_by_email(args.email.strip()).uid
    except fb_auth.UserNotFoundError:
        sys.exit("No Firebase account uses %s." % args.email)

    profile = store.get_profile(uid)
    if profile is None:
        sys.exit("%s has a Firebase account but no profile yet. "
                 "Sign in to the site once, then run this again." % args.email)

    if args.action != "show":
        store.set_role(uid, args.action)
        profile = store.get_profile(uid)
    print("%s (%s): role = %s" % (args.email, profile.get("username"),
                                  profile.get("role") or store.ROLE_USER))


if __name__ == "__main__":
    main()
