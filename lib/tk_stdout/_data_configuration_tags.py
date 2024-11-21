"""
Store default and user defined tkinter configuration tags for stdout color
output.

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from functools import wraps
from typing import Any
from dataclasses import dataclass, field

from ._data_tag import _Tag

@dataclass
class _ConfigurationTagManager:

	_tags: dict = field(default_factory=dict)

	def __post_init__(self):
		""" setup default  tags for dataclass after init """
		self.addTag('INFO', 'AntiqueWhite1')
		self.addTag('ERROR', 'red2')
		self.addTag('SUCCESS', 'green4')
		self.addTag('WARNING', 'goldenrod1')

	def guard_key_unique(self, func: function) -> Any:
		"""WRAPPER METHOD

		:param method: function to wrap. Must have parameters class and key.
		Key is the what will be verified for uniqueness.
		:type method: function
		:raises ValueError: key already exists
		:return: wrapping function return value
		:rtype: Any
		"""
		@wraps(func)
		def wrapper(key, *args):
			key = key.upper() # ensure upper case keys
			# Guard clause logic
			if key in self._tags.keys():
				raise ValueError(f"{key} already exists in tags.")
			return func(key, *args)
		return wrapper

	@property # apply wrapper method with self as argument
	def addTag(self) -> function:
		""" WRAPPER METHOD
		wrap _addTag with self as argument

		:return: wrapped private function
		:rtype: function
		"""
		return self.guard_key_unique(self._addTag)
	
	def _addTag(self, key: str, color: str):
		""" add key and tag to the tag dict

		:param key: user defined key
		:type key: str
		:param color: color to applied to tag
		:type color: str
		:raises ValueError: key already exists
		"""
		self._tags[key]  = _Tag(key, color)

	def getTagsKeys(self) -> list:
		""" tag identifier keys

		:return: string tag identifier list
		:rtype: list
		"""
		return list(self._tags.keys())
	
	def getTags(self) -> list:
		"""_summary_

		:return: _description_
		:rtype: list
		"""
		return list(self._tags.values())