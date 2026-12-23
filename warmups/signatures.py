"""Five invented, messy signatures for the extractor. Every name, company and number is made up."""

SIGNATURES = {
    "no-phone": """\
Thanks for the quick turnaround.

Hana Lindqvist
Operations Manager, Fjordline Supply
hana.lindqvist@fjordline.example""",
    "ext-only": """\
Please call me about the invoice.

Rubén Salazar
Finance Controller | Ardent Mills
ruben.salazar@ardentmills.example
ext. 4417""",
    "comma-domain": """\
Looking forward to it.

Chidi Mbeki
Partnerships Lead, Saltmarsh Digital
chidi.mbeki@saltmarshdigital,example
+27 21 555 0188""",
    "two-numbers": """\
Best regards,

Elodie Marchetti
Regional Director, Verdant Optics
elodie.marchetti@verdantoptics.example
Office: +33 1 55 55 01 21
Mobile: +33 6 55 55 01 22""",
    "nested-thread": """\
Forwarding in case it helps. - Anna

From: Bruno Costa <bruno.costa@harborpoint.example>
Subject: Fwd: renewal terms

Can you take a look at what Carla sent last month?

> On Mar 3, Carla Nwosu wrote:
> The renewal terms are attached.
>
> Carla Nwosu
> Head of Legal, Harbor Point Insurance
> carla.nwosu@harborpoint.example
> +1 646 555 0133""",
}

# Day 11: names her company, has no phone number. The tool has nothing to add here.
NO_NUMBER = """\
Happy to move forward on this.

Farah Haddad
Head of Procurement, Calloway Textiles
farah.haddad@calloway.example"""
