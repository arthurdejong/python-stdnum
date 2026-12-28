# vat.py - functions for handling Saudi Arabia VAT numbers
# coding: utf-8
#
# Copyright (C) 2026 Mohamed Abdelbaky
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 2.1 of the License, or (at your option) any later version.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, see <https://www.gnu.org/licenses/>.

"""VAT (Saudi Arabia value added tax number).

The Saudi VAT number is issued by the Zakat, Tax and Customs Authority (ZATCA)
to businesses that are registered for value added tax. It consists of 15
digits. The first and the last digit are always 3 and an eleventh digit of 1
marks the number of a VAT group.

The first ten digits appear to be the Tax Identification Number (TIN) of the
taxpayer: one digit for the Gulf state, an eight-digit serial number and a
check digit. That the TIN has a check digit is documented, but we found no
published calculation. The weights used here were worked out from VAT numbers
that companies have published. No number with a 0 as its check digit has been
seen.

More information:

* https://www.oecd.org/content/dam/oecd/en/topics/policy-issue-focus/aeoi/saudi-arabia-tin.pdf
* https://zatca.gov.sa/en/E-Invoicing/Introduction/Guidelines/Documents/E-invoicing-Detailed-Technical-Guideline.pdf
* https://zatca.gov.sa/en/eServices/Pages/TaxpayerLookup.aspx

>>> validate('300000699600003')
'300000699600003'
>>> validate('300 000 699 600 003')
'300000699600003'
>>> validate('٣٠٠٠٠٠٦٩٩٦٠٠٠٠٣')
'300000699600003'
>>> validate('300000699700003')
Traceback (most recent call last):
    ...
InvalidChecksum: ...
>>> validate('3000006996')  # only the TIN
Traceback (most recent call last):
    ...
InvalidLength: ...
>>> validate('30000069960000A')
Traceback (most recent call last):
    ...
InvalidFormat: ...
"""

from __future__ import annotations

from stdnum.exceptions import *
from stdnum.util import clean, isdigits


_ARABIC_DIGITS = str.maketrans(
    # Arabic-Indic digits
    '٠١٢٣٤٥٦٧٨٩' +
    # Persian (extended Arabic-Indic) digits
    '۰۱۲۳۴۵۶۷۸۹',
    '0123456789' * 2)


def compact(number: str) -> str:
    """Convert the number to the minimal representation. This strips the
    number of any valid separators, removes surrounding whitespace and
    converts Arabic-Indic and Persian digits."""
    return clean(number, ' -').translate(_ARABIC_DIGITS)


def calc_check_digit(number: str) -> str:
    """Calculate the check digit, which is the tenth digit of the number."""
    # These weights were worked out from published VAT numbers. They are the
    # prime numbers from 3 to 31 without 11.
    weights = (3, 5, 7, 13, 17, 19, 23, 29, 31)
    # No number with a 0 as its check digit has been seen, so we do not know
    # what happens when the calculation gives 0 or 10. Refusing a real number
    # is worse than accepting a wrong one, so both become a 0 here.
    return str(-sum(w * int(n) for w, n in zip(weights, number)) % 11 % 10)


def validate(number: str) -> str:
    """Check if the number is a valid Saudi Arabia VAT number. This checks
    the length, formatting and check digit."""
    number = compact(number)
    if not isdigits(number):
        raise InvalidFormat()
    if len(number) != 15:
        raise InvalidLength()
    if number[0] != '3' or number[-1] != '3':
        raise InvalidComponent()
    if calc_check_digit(number) != number[9]:
        raise InvalidChecksum()
    return number


def is_valid(number: str) -> bool:
    """Check if the number is a valid Saudi Arabia VAT number."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False
