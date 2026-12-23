"""Five invented emails for trying the extractor prompt, each with the record it should give.

Every person, company and address here is made up. Never paste a real email into a repo.
These are trial inputs: none of them may appear in the prompt file as an example.
"""

from warmups.signatures import SIGNATURES

TIDY = """\
Thanks, and talk soon.

Marta Kowalczyk
Head of Platform | Lumen Freight
marta.kowalczyk@lumenfreight.example
+1 (415) 555-0142"""

FORWARD = """\
Sam, can you add this guy to the CRM? Skip the phone number, he asked us not to call him.
Lena

---------- Forwarded message ----------
From: Viktor Hale <viktor.hale@brightquarry.example>
Subject: Re: pilot next quarter

Happy to run the pilot. Send the paperwork to me directly.

Viktor Hale
VP Engineering, Bright Quarry
m: +44 20 7946 0155"""

FIRST_NAME = """\
Can you send the deck before Friday? Thanks!

Priya
priya.raman@northwindtools.example"""

NO_TITLE = """\
Great meeting you at the conference.

Tomás Echeverría
Cobalt Harbor Logistics
tomas@cobaltharbor.example
+1 212 555 0176"""

NO_PHONE = """\
Sounds good, see you Thursday.

Best,
Daniel Okafor
Staff Engineer, Tidewater Labs
daniel@tidewaterlabs.example"""

THREAD = SIGNATURES["nested-thread"]  # A forwards B, who quotes C: the contact is B


def record(name, title, company, email, phone) -> dict:
    return {"name": name, "title": title, "company": company, "email": email, "phone": phone}


# name -> (the email, the record you expect back)
TRIALS = {
    "tidy": (
        TIDY,
        record(
            "Marta Kowalczyk",
            "Head of Platform",
            "Lumen Freight",
            "marta.kowalczyk@lumenfreight.example",
            "+1 (415) 555-0142",
        ),
    ),
    "forward": (
        FORWARD,
        record(
            "Viktor Hale",
            "VP Engineering",
            "Bright Quarry",
            "viktor.hale@brightquarry.example",
            "+44 20 7946 0155",
        ),
    ),
    "first-name": (
        FIRST_NAME,
        record("Priya", None, None, "priya.raman@northwindtools.example", None),
    ),
    "no-title": (
        NO_TITLE,
        record(
            "Tomás Echeverría",
            None,
            "Cobalt Harbor Logistics",
            "tomas@cobaltharbor.example",
            "+1 212 555 0176",
        ),
    ),
    "no-phone": (
        NO_PHONE,
        record(
            "Daniel Okafor",
            "Staff Engineer",
            "Tidewater Labs",
            "daniel@tidewaterlabs.example",
            None,
        ),
    ),
    "empty": ("", record(None, None, None, None, None)),
    "thread": (
        THREAD,
        record("Bruno Costa", None, None, "bruno.costa@harborpoint.example", None),
    ),
}
