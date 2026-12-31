# vatin.py - function to validate any given VATIN.
#
# Copyright (C) 2020 Leandro Regueiro
# Copyright (C) 2021-2024 Arthur de Jong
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

"""VATIN (International value added tax identification number)

The number VAT identification number (VATIN) is an identifier used in many
countries. It starts with an ISO 3166-1 alpha-2 (2 letters) country code
(except for Greece, which uses EL, instead of GR) and is followed by the
country-specific identifier.

This module supports all VAT numbers that are supported in python-stdnum.

More information:

* https://en.wikipedia.org/wiki/VAT_identification_number

>>> validate('FR 40 303 265 045')
'FR40303265045'
>>> validate('DE136,695 976')
'DE136695976'
>>> validate('BR16.727.230/0001-97')
'BR16727230000197'
>>> validate('FR 40 303')
Traceback (most recent call last):
    ...
InvalidLength: ...
>>> validate('XX')
Traceback (most recent call last):
    ...
InvalidComponent: ...
"""

from __future__ import annotations

import re

from stdnum.exceptions import *
from stdnum.util import NumberValidationModule, clean, get_cc_module


# Cache of country code modules
_country_modules = dict()


def _get_cc_module(cc: str) -> NumberValidationModule:
    """Get the VAT number module based on the country code."""
    # Greece uses a "wrong" country code, special case for Northern Ireland
    cc = cc.lower().replace('el', 'gr').replace('xi', 'gb')
    if not re.match(r'^[a-z]{2}\Z', cc):
        raise InvalidFormat()
    if cc not in _country_modules:
        _country_modules[cc] = get_cc_module(cc, 'vat')
    module = _country_modules[cc]
    if not module:
        raise InvalidComponent()  # unknown/unsupported country code
    return module


# Country codes whose VAT module expects the country code to be part
# of the number (and retains it in the validated number) instead of
# accepting the number without it. For all other countries the module
# is passed the number without the country code and the country code
# is prefixed to the result.
_prefix_country_codes = frozenset(['ch', 'eu', 'im', 'om', 'ro'])


def _has_duplicate_country_code(number: str) -> bool:
    """Check whether the number repeats its country code.

    Some country modules accept (and strip) their own country prefix,
    so validate() below would otherwise accept numbers with a
    duplicated country code such as 'BE BE 0308.357.159'. Greece
    (EL/GR) and Northern Ireland (XI/GB) use alternate codes, which
    count as duplicates of each other, and Swiss numbers carry a
    'CHE' prefix. The repeated code only counts as a duplicate when
    it stands on its own (followed by a separator, a digit or the
    end of the number): in 'MX MXDE 111111 GR2' the second 'MX' is
    part of the number itself.
    """
    cc = number[:2].upper()
    aliases = {'EL': ('EL', 'GR'), 'GR': ('EL', 'GR'),
               'XI': ('XI', 'GB'), 'GB': ('XI', 'GB'),
               'CH': ('CHE',)}.get(cc, (cc,))
    return bool(re.match(
        r'[\s\-./:,]*(?:%s)(?![A-Za-z])' % '|'.join(aliases),
        number[2:], re.IGNORECASE))


def compact(number: str) -> str:
    """Convert the number to the minimal representation."""
    number = clean(number)
    module = _get_cc_module(number[:2])
    if number[:2].lower() in _prefix_country_codes:
        return module.compact(number)
    return number[:2].upper() + module.compact(number[2:])


def validate(number: str) -> str:
    """Check if the number is a valid VAT number.

    This performs the country-specific check for the number.
    """
    number = clean(number, '')
    module = _get_cc_module(number[:2])
    if _has_duplicate_country_code(number):
        raise InvalidFormat()
    if number[:2].lower() in _prefix_country_codes:
        return module.validate(number)
    return number[:2].upper() + module.validate(number[2:])


def is_valid(number: str) -> bool:
    """Check if the number is a valid VAT number."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False
