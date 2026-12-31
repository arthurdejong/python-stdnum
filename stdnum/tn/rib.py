# rib.py - functions for handling Tunisian bank account numbers
# coding: utf-8
#
# Copyright (C) 2026 Montassar Ben Mesmia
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

"""RIB (Relevé d'Identité Bancaire, Tunisian bank account number).

The RIB identifies an account at a Tunisian bank or at the post office, where
it is also called RIP (Relevé d'Identité Postale). It is the country-specific
part of Tunisian IBANs.

The number consists of 20 digits: a 2 digit bank code, a 3 digit branch code, a
13 digit account number and 2 check digits (clé RIB). This module does not
check if the bank or branch code exists.

More information:

* https://www.cnb.cz/export/sites/cnb/cs/platebni-styk/.galleries/iban/download/TR201.pdf
  (ECBS TR201, PDF pages 171-174)

>>> validate('10 006 0351835984788 31')
'10006035183598478831'
>>> validate('10 006 0351835984788 32')  # invalid check digits
Traceback (most recent call last):
    ...
InvalidChecksum: ...
>>> validate('10 006 0351835984788')
Traceback (most recent call last):
    ...
InvalidLength: ...
>>> calc_check_digits('10 006 0351835984788')
'31'
>>> format('10006035183598478831')
'10 006 0351835984788 31'
>>> to_iban('10 006 0351835984788 31')
'TN5910006035183598478831'
"""

from __future__ import annotations

from stdnum.exceptions import *
from stdnum.util import clean, isdigits


def compact(number: str) -> str:
    """Convert the number to the minimal representation. This strips the
    number of any valid separators and removes surrounding whitespace."""
    return clean(number, ' -./')


def calc_check_digits(number: str) -> str:
    """Calculate the check digits for the number. The number passed should not
    have the check digits included."""
    return '%02d' % (97 - int(compact(number) + '00') % 97)


def validate(number: str) -> str:
    """Check if the number is a valid RIB. This checks the length, formatting
    and check digits."""
    number = compact(number)
    if not isdigits(number):
        raise InvalidFormat()
    if len(number) != 20:
        raise InvalidLength()
    if calc_check_digits(number[:-2]) != number[-2:]:
        raise InvalidChecksum()
    return number


def is_valid(number: str) -> bool:
    """Check if the number is a valid RIB."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False


def to_iban(number: str) -> str:
    """Convert the number to an IBAN."""
    from stdnum import iban
    number = compact(number)
    return 'TN' + iban.calc_check_digits('TN00' + number) + number


def format(number: str) -> str:
    """Reformat the number to the standard presentation format."""
    number = compact(number)
    return ' '.join([number[:2], number[2:5], number[5:18], number[18:]])
