class BaseType:
	__slots__ = ("name",)
	def __init__(self, name):
		self.name = name

	def nice_name(self):
		return self.name

# Строка
class String(BaseType):
	__slots__ = ("Length","IsVariable")
	def __init__(self,Length,IsVariable):
		super().__init__("Строка")
		self.Length = Length
		self.IsVariable = IsVariable

# Число
class Number(BaseType):
	__slots__ = ("Digits","FractionDigits","NonNegative")
	def __init__(self,Digits,FractionDigits,NonNegative):
		super().__init__("Число")
		self.Digits = Digits
		self.FractionDigits = FractionDigits
		self.NonNegative = NonNegative

# Ссылка
# ObjectName - имя объекта конфигурации на который указывает ссылка
class Reference(BaseType):
	__slots__ = ("ObjectName", "RefType")
	def __init__(self,ObjectName,RefType):
		super().__init__("Ссылка")
		self.ObjectName = ObjectName
		self.RefType = RefType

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

# Хранилище типов
class TypeStorage:
	def __init__(self):
		self.numbers = {}
		self.strings = {}
		self.refs = {}
		self.defined_types = {}
		self.non_complex_types = {
			"xs:boolean": NotComplexType("Булевое значение"),
			"v8:ValueStorage": NotComplexType("Хранилище значения"),
			"default": NotComplexType("Не загруженный тип"),
		}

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

	def get_not_complex_type(self, xml_repr):
		return self.non_complex_types.get(xml_repr, self.non_complex_types["default"])

	def get_defined_type(self, name):
		return self.defined_types[name]

	def register_defined_type(self, name, parsed_type):
		self.defined_types[name] = DefinedType(name, parsed_type)