import properties as p
from .xmltools import (
	get_mdo_ns,
	new_file,
	tostring,
	new_mdo_xml,
	new_node,
	add_properties_node,
)
from .enums import NodeType, StorageType
from .Node import Node
from .StoreNode import StoreNode
from lxml import etree

# Корневой узел конфигурации
class RootNode(Node):
	emoji = "🟡"
	can_display_properties_page = True

	def __init__(
		self,
		Name,
		Synonym,
		Comment,
		IncludeHelpInContents,
		HelpHTMLContent,
		ConfigurationExtensionCompatibilityMode_,
		DefaultRunMode_,
		Vendor,
		Version,
		UpdateCatalogAddress,
		UseManagedFormInOrdinaryApplication,
		UseOrdinaryFormInManagedApplication,
		ScriptVariant,):

		ID = "root"

		# Хранилища объектов
		self.store_lang = StoreNode("⋮💬", "Языки", ID, StorageType.LANGUAGES)
		self.store_catalog = StoreNode("⋮📦", "Справочники", ID, StorageType.CATALOGS)
		self.store_subsystem = StoreNode("⋮🗂️", "Подсистемы", ID, StorageType.SUBSYSTEMS)
		self.store_commonmodule = StoreNode("⋮📃", "Общие модули", ID, StorageType.COMMON_MODULES)
		self.store_http_service = StoreNode("⋮\N{GLOBE WITH MERIDIANS}", "HTTP сервисы", ID, StorageType.HTTP_SERVICES)
		self.store_defined_type = StoreNode("⋮🔗", "Определяемые типы", ID, StorageType.DEFINED_TYPES)

		super().__init__(
			ID,
			Name,
			Synonym,
			Comment,
			NodeType.CONFIGURATION,
			[
				self.store_subsystem,
				self.store_commonmodule,
				self.store_defined_type,
				self.store_lang,
				self.store_catalog,
				self.store_http_service,
			]
		)
		self.IncludeHelpInContents = IncludeHelpInContents
		self.HelpHTMLContent = HelpHTMLContent
		self.ConfigurationExtensionCompatibilityMode = ConfigurationExtensionCompatibilityMode_
		self.DefaultRunMode = DefaultRunMode_
		self.Vendor = Vendor
		self.Version = Version
		self.UseManagedFormInOrdinaryApplication = UseManagedFormInOrdinaryApplication
		self.UseOrdinaryFormInManagedApplication = UseOrdinaryFormInManagedApplication
		self.UpdateCatalogAddress = UpdateCatalogAddress
		self.ManagedApplicationModule = None
		self.SessionModule = None
		self.DefaultLanguage = None
		self.ScriptVariant = ScriptVariant

	def get_properties(self, configuration):
		return super().get_properties(configuration) + [
			p.SourceCode("ManagedApplicationModule", self, self.ManagedApplicationModule),
			p.SourceCode("SessionModule", self, self.SessionModule),
			p.SourceCode("ExternalConnectionModule", self, self.ExternalConnectionModule),
			p.Text("Vendor", self, self.Vendor),
			p.Text("Version", self, self.Version),
			p.Text("UpdateCatalogAddress", self, self.UpdateCatalogAddress),
			p.Enum("DefaultRunMode", self, self.DefaultRunMode),
			p.Object("DefaultLanguage", self, self.DefaultLanguage, self.store_lang, True),
			p.Enum("ScriptVariant", self, self.ScriptVariant),
		]

	def export(self, dir_path):
		ns 		= get_mdo_ns()
		mdo 	= new_mdo_xml(ns)

		new_node(mdo, self)

		internal_info 	= etree.SubElement(mdo, "InternalInfo")
		props 			= add_properties_node(mdo)

		# Заполнение свойств
		for p in self.get_properties(self):
			p.export(props, ns)
		
		# Configuration.xml
		with new_file(dir_path, "Configuration") as f:	
			content = tostring(mdo)
			f.write(content)

		print("export done")