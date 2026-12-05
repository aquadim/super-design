import logging as l
from .enums import NodeType
from enum import Enum

class TypeKind(Enum):
	REGULAR = 1
	NUMBER = 2
	STRING = 3

class BaseType:
	__slots__ = ("name","kind")
	def __init__(self, name, kind = TypeKind.REGULAR):
		self.name = name
		self.kind = kind

	def nice_name(self):
		return self.name

# Строка
class String(BaseType):
	__slots__ = ("Length","IsVariable")
	def __init__(self,Length,IsVariable):
		super().__init__("Строка", TypeKind.STRING)
		self.Length = Length
		self.IsVariable = IsVariable

# Число
class Number(BaseType):
	__slots__ = ("Digits","FractionDigits","NonNegative")
	def __init__(self,Digits,FractionDigits,NonNegative):
		super().__init__("Число", TypeKind.NUMBER)
		self.Digits = Digits
		self.FractionDigits = FractionDigits
		self.NonNegative = NonNegative

# Дата
class Date(BaseType):
	def __init__(self):
		super().__init__("Дата")

# Время
class Time(BaseType):
	def __init__(self):
		super().__init__("Время")

# Дата + время
class DateTime(BaseType):
	def __init__(self):
		super().__init__("Дата и время")

class NotComplexType(BaseType):
	def __init__(self, name):
		super().__init__(name)

class DefinedType(BaseType):
	__slots__ = ("InnerType",)
	def __init__(self,name,InnerType):
		super().__init__(name)
		self.InnerType = InnerType

	def nice_name(self):
		return self.name + " (" + self.InnerType.nice_name() + ")"

class Reference(BaseType):
	def __init__(self, name, refers_to_type):
		super().__init__(name)
		self.refers_to_type = refers_to_type
		self.refers_to_node = None # загружается в конце процесса

	def nice_name(self):
		return f"{self.refers_to_type.written_for_ref()}.{self.name}"

# Хранилище типов
class TypeStorage:
	def __init__(self):
		self.numbers = {}
		self.strings = {}
		
		# Ссылки на объекты
		self.refs = {
			NodeType.CATALOG: {},
			NodeType.DOCUMENT: {},
			NodeType.ENUM: {},
		}
		
		# Определяемые типы
		self.defined_types = {}

		# Другие типы
		self.non_complex_types = {
			"xs:boolean": NotComplexType("Булевое значение"),
			"v8:ValueStorage": NotComplexType("Хранилище значения"),
			"v8:UUID": NotComplexType("Уникальный идентификатор"),
			"default": NotComplexType("Не загруженный тип"),
		}

		# Время
		self.date = Date()
		self.time = Time()
		self.datetime = DateTime()

		# Заглушки
		self.not_loaded_ref = NotComplexType("Не загруженная ссылка")
	
	def get_ref_type(self, node_type, name):
		if not node_type in self.refs:
			l.error(f"Не удаётся зарегистрировать ссылочный тип для {str(node_type)}")
			return self.non_complex_types["default"]

		if name in self.refs[node_type]:
			return self.refs[node_type][name]
		ref = Reference(name, node_type)
		self.refs[node_type][name] = ref
		return ref
	
	def get_not_loaded_ref(self, kind):
		l.error(f"Запрашивается не загруженная ссылка для вида ссылки: {kind}")
		return self.not_loaded_ref

	def get_number_type(self, digits, fraction_digits, non_negative):
		key = f"{digits}.{fraction_digits}.{non_negative}"
		if key in self.numbers:
			return self.numbers[key]

		num = Number(digits, fraction_digits, non_negative)
		self.numbers[key] = num
		return num

	def get_string_type(self, AllowedLength, IsVariable):
		if IsVariable:
			m = -1
		else:
			m = 1
		key = AllowedLength * m
		if key in self.strings:
			return self.strings[key]
		else:
			self.strings[key] = String(AllowedLength, IsVariable)
			return self.strings[key]

	def get_datetime_type(self, kind):
		if kind == "Date":
			return self.date
		elif kind == "Time":
			return self.time
		else:
			return self.datetime

	def get_not_complex_type(self, xml_repr):
		item = self.non_complex_types.get(xml_repr)
		if item == None:
			l.error(f"Неизвестный тип: {xml_repr}")
			return self.non_complex_types["default"]
		return item

	def get_defined_type(self, name):
		return self.defined_types[name]

	def register_defined_type(self, name, parsed_type):
		self.defined_types[name] = DefinedType(name, parsed_type)