# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe

def get_context(context):
    context.no_cache = 1
    return {}