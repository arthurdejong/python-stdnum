# iban.py - functions for handling Tunisian IBANs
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

"""Tunisian IBAN (International Bank Account Number).

The IBAN is used to identify bank accounts across national borders. The
Tunisian IBAN is built up of the IBAN prefix (TN) and check digits, followed by
the 20 digit RIB (Relevé d'Identité Bancaire).

>>> validate('TN59 1000 6035 1835 9847 8831')
'TN5910006035183598478831'
>>> to_rib('TN59 1000 6035 1835 9847 8831')
'10006035183598478831'
>>> format('TN5910006035183598478831')
'TN59 1000 6035 1835 9847 8831'
>>> validate('GR1601101050000010547023795')  # different country
Traceback (most recent call last):
    ...
InvalidComponent: ...
>>> validate('TN60 1000 6035 1835 9847 8831')  # invalid IBAN check digits
Traceback (most recent call last):
    ...
InvalidChecksum: ...
>>> validate('TN32 1000 6035 1835 9847 8832')  # invalid RIB check digits
Traceback (most recent call last):
    ...
InvalidChecksum: ...
"""

from __future__ import annotations

from stdnum import iban
from stdnum.exceptions import *
from stdnum.tn import rib


__all__ = ['compact', 'format', 'to_rib', 'validate', 'is_valid']


compact = iban.compact
format = iban.format


def to_rib(number: str) -> str:
    """Return the RIB (Relevé d'Identité Bancaire) part of the number."""
    number = compact(number)
    if not number.startswith('TN'):
        raise InvalidComponent()
    return number[4:]


def validate(number: str) -> str:
    """Check if the number provided is a valid Tunisian IBAN."""
    number = iban.validate(number, check_country=False)
    rib.validate(to_rib(number))
    return number


def is_valid(number: str) -> bool:
    """Check if the number provided is a valid Tunisian IBAN."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False
