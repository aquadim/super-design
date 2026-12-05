# Модуль загрузки модели конфигурации из XML файлов
from lxml import etree as ET
import model
import os
from pathlib import Path
import logging as l


# Возвращает все объекты указанного класса из Configuration.xml
def get_dumped_objects(root_children, kind, ns):
    return root_children.findall(f"md:{kind}", ns)


# Возвращает папку объекта
# Для /Subsystems/УИ_УниверсальныеИнструменты.xml и dir_name = Subsystems
# Вывод /Subsystems/УИ_УниверсальныеИнструменты/Subsystems/
def get_object_any_dir(obj_path, dir_name):
    obj_dir = os.path.dirname(obj_path)
    obj_name = obj_path.stem
    return os.path.join(obj_dir, obj_name, dir_name)


# Возвращает Ext папку объекта
# Для /Subsystems/УИ_УниверсальныеИнструменты.xml
# Вывод /Subsystems/УИ_УниверсальныеИнструменты/Ext/
def get_object_ext_dir(obj_path):
    return get_object_any_dir(obj_path, "Ext")


# Возвращает путь к модулю
# Для /Catalogs/УИ_Алгоритмы.xml
# Вывод /Catalogs/УИ_Алгоритмы.xml/Ext/Module.bsl
def get_module_path(obj_path, module_name="Module.bsl"):
    return os.path.join(get_object_ext_dir(obj_path), module_name)


# Возвращает путь к модулю объекта
# Для /Catalogs/УИ_Алгоритмы.xml
# Вывод /Catalogs/УИ_Алгоритмы.xml/Ext/ObjectModule.bsl
def get_object_module_path(obj_path):
    return os.path.join(get_object_ext_dir(obj_path), "ObjectModule.bsl")


# Возвращает путь к модулю менеджера объекта
# Для /Catalogs/УИ_Алгоритмы.xml
# Вывод /Catalogs/УИ_Алгоритмы.xml/Ext/ManagerModule.bsl
def get_manager_module_path(obj_path):
    return os.path.join(get_object_ext_dir(obj_path), "ManagerModule.bsl")


# Возвращает значение строкового свойства
def parse_string(props_obj, tag_name, ns):
    return props_obj.find("md:"+tag_name, ns).text


# Возвращает значение численного свойства
def parse_int(props_obj, tag_name, ns):
    return int(props_obj.find("md:"+tag_name, ns).text)


# Возвращает значение булевого свойства
def parse_bool(props_obj, tag_name, ns):
    return props_obj.find(f"md:{tag_name}", ns).text == "true"


# Возвращает значение локализованной строки
def parse_localized_string(language_collection, props_obj, tag_name, ns):
    items = props_obj.find(f"md:{tag_name}", ns).findall("v8:item", ns)
    d = {}
    parsed = {}
    for i in items:
        language_code = i.find("v8:lang", ns).text
        content = i.find("v8:content", ns).text
        parsed[language_code] = content

    for lang_ptr in language_collection:
        if lang_ptr.LanguageCode in parsed:
            d[lang_ptr] = parsed[lang_ptr.LanguageCode]

    return d


# Возвращает значение перечисления свойства
def parse_enum(props_obj, tag_name, ns, enum_class):
    value = props_obj.find(f"md:{tag_name}", ns).text
    try:
        return enum_class.__members__[value]
    except KeyError:
        l.error(f"Не распознан вариант {value} перечисления {enum_class}")
        return None

def parse_object(props_obj, tag_name, ns, storage_node):
    value = props_obj.find(f"md:{tag_name}", ns).text
    _, name = value.split(".")
    return storage_node.name_to_node[name]

# storage - словарь, Имя объекта: ссылка на узел конфигурации
def parse_multiple_objects(props_obj, tag_name, ns, storage):
    values = props_obj.find(f"md:{tag_name}", ns)
    items = values.findall("xr:Item", ns)
    parsed = []
    for item in items:
        parts = item.text.split(".")
        if parts[0] == "Catalog":
            parsed.append(storage[parts[1]])
        else:
            l.warn(f"STUB: загружать {parts[0]} во владельцах справочника")
    return parsed

def parse_type(props_obj, tag_name, type_storage, ns):
    type_obj = props_obj.find(f"md:{tag_name}", ns)
    type_xml = type_obj.find("v8:Type", ns)
    if type_xml == None:
        type_xml = type_obj.find("v8:TypeSet", ns)
    if type_xml == None:
        l.error("Не удалось найти тип")
        return type_storage.get_not_complex_type("default")
    type_base = type_xml.text

    parts = type_base.split(":")
    if parts[0] == "xs":
        if parts[1] == "string":
            # Строка
            return type_storage.get_string_type(0,True)
        
        elif parts[1] == "decimal":
            # Число
            
            # Сбор квалификаторов числа
            qualifiers = type_obj.find("v8:NumberQualifiers", ns)
            digits = qualifiers.find("v8:Digits", ns)
            fraction_digits = qualifiers.find("v8:FractionDigits", ns)
            allowed_sign = qualifiers.find("v8:AllowedSign", ns)

            return type_storage.get_number_type(
                digits.text,
                fraction_digits,
                allowed_sign,
            )

        elif parts[1] == "dateTime":
            # Дата/время

            # Определение квалификаторов даты
            qualifiers = type_obj.find("v8:DateQualifiers", ns)
            kind = qualifiers.find("v8:DateFractions", ns).text
            
            return type_storage.get_datetime_type(kind)
    
    elif parts[0] == "cfg":
        class_parts = parts[1].split(".")
        if len(class_parts) == 2:
            _class, name = class_parts
            if _class == "DefinedType":
                # Определяемый тип
                return type_storage.get_defined_type(name)
            elif _class == "CatalogRef":
                # Ссылка на справочник
                return type_storage.get_ref_type(model.enums.NodeType.CATALOG, name)
            elif _class == "DocumentRef":
                # ссылка на документ
                return type_storage.get_ref_type(model.enums.NodeType.DOCUMENT, name)
            elif _class == "EnumRef":
                # ссылка на перечисление
                return type_storage.get_ref_type(model.enums.NodeType.ENUM, name)
            else:
                # незагруженная ссылка
                return type_storage.get_not_loaded_ref(_class)

    # Не смогли определить тип
    type_obj = type_storage.get_not_complex_type(type_base)
    return type_obj

# Загрузка реквизитов объекта
def collect_attributes(configuration, obj, parent_node, type_storage, ns):
    child_objects = obj.find("md:ChildObjects", ns)
    attributes = child_objects.findall("md:Attribute", ns)
    output = []
    for a in attributes:
        props = a.find("md:Properties", ns)

        parsed_name = parse_string(props, "Name", ns)
        parsed_type = parse_type(props, "Type", type_storage, ns)

        attribute = model.AttributeNode(
            parsed_name,
            parse_localized_string(configuration.store_lang.children, props, "Synonym", ns),
            parse_string(props, "Comment", ns),
            parent_node,
            parsed_type,
            parse_bool(props, "PasswordMode", ns),
        )
        output.append(attribute)
    return output

# Загрузка объектов конфигурации
def collect_objects(p, configuration, collection_name, mdo_name, items, parse_func, type_storage, ns):
    obj_dir = os.path.join(p, collection_name)
    collection = {}
    xml_props = {}
    for item in items:
        obj_path    = Path(os.path.join(obj_dir, item.text + ".xml"))
        mdo         = ET.parse(obj_path).getroot()
        obj         = mdo.find(f"md:{mdo_name}", ns)
        props       = obj.find("md:Properties", ns)
        parsed_object = parse_func(configuration, obj_path, obj, props, type_storage, ns)
        collection[parsed_object.name] = parsed_object
        xml_props[parsed_object.name] = props

    return collection, xml_props


# Загрузка языков
def collect_languages(p, items, ns):
    obj_dir = os.path.join(p, "Languages")
    collection = []
    props_objs = []

    for item in items:
        obj_path    = Path(os.path.join(obj_dir, item.text + ".xml"))
        mdo         = ET.parse(obj_path).getroot()
        obj         = mdo.find("md:Language", ns)
        props       = obj.find("md:Properties", ns)

        lang = model.LanguageNode(
            parse_string(props, "Name", ns),
            None,
            parse_string(props, "Comment", ns),
            parse_string(props, "LanguageCode", ns),
        )

        collection.append(lang)
        props_objs.append(props)

    for idx, item in enumerate(collection):
        # Загрузить синонимы для всех языков
        props = props_objs[idx]
        item.Synonym = parse_localized_string(collection, props, "Synonym", ns)

    return collection


# XML -> Подсистема
def parse_func_Subsystem(configuration, obj_path, obj, props, type_storage, ns):
    subsystem = model.SubsystemNode(
        parse_string(props, "Name", ns),
        parse_localized_string(configuration.store_lang.children, props, "Synonym", ns),
        parse_string(props, "Comment", ns),
        parse_bool(props, "IncludeInCommandInterface", ns),
        parse_bool(props, "UseOneCommand", ns),
        parse_localized_string(configuration.store_lang.children, props, "Explanation", ns),
    )

    # Состав подсистемы
    content_xml = props.find("md:Content", ns)
    items = content_xml.findall("xr:Item", ns)
    for item in items:
        item_id = item.text
        id_parts = item_id.split(".")

        store_node = None
        if id_parts[0] == "Catalog":
            store_node = configuration.store_catalog
        elif id_parts[0] == "CommonModule":
            store_node = configuration.store_commonmodule
        else:
            # Неизвестный вид объекта
            # TODO log
            continue
        node = store_node.name_to_node[id_parts[1]]
        subsystem.Content.append(node)

    # Поиск подчиненных подсистем
    children_xml = obj.find("md:ChildObjects", ns)
    if len(children_xml) > 0:
        children, _ = collect_objects(
            os.path.dirname(get_object_ext_dir(obj_path)),
            configuration,
            "Subsystems",
            "Subsystem",
            children_xml,
            parse_func_Subsystem,
            type_storage,
            ns
        )
        for k in children:
            subsystem.children.append(children[k])

    return subsystem


# XML -> Справочник
def parse_func_Catalog(configuration, obj_path, obj, props, type_storage, ns):
    node = model.CatalogNode(
        parse_string(props, "Name", ns),
        parse_localized_string(configuration.store_lang.children, props, "Synonym", ns),
        parse_string(props, "Comment", ns),
        parse_bool(props, "Hierarchical", ns),
        parse_enum(props, "HierarchyType", ns, model.enums.HierarchyType),
        parse_bool(props, "LimitLevelCount", ns),
        parse_int(props, "LevelCount", ns),
        parse_bool(props, "FoldersOnTop", ns),
        parse_localized_string(configuration.store_lang.children, props, "ObjectPresentation", ns),
        parse_localized_string(configuration.store_lang.children, props, "ExtendedObjectPresentation", ns),
        parse_localized_string(configuration.store_lang.children, props, "ListPresentation", ns),
        parse_localized_string(configuration.store_lang.children, props, "ExtendedListPresentation", ns),
        parse_localized_string(configuration.store_lang.children, props, "Explanation", ns),
        parse_enum(props, "SubordinationUse", ns, model.enums.SubordinationUse),
        parse_bool(props, "Autonumbering", ns),
        parse_bool(props, "CheckUnique", ns),
        parse_enum(props, "CodeSeries", ns, model.enums.CodeSeries),
    )
    attributes = collect_attributes(configuration, obj, node, type_storage, ns)
    if len(attributes) != 0:
        node.store_attribute.add_bulk(attributes)

    node.ObjectModule = model.LazySourceCode(get_object_module_path(obj_path), node, model.enums.SourceCodeType.OBJECT)
    node.ManagerModule = model.LazySourceCode(get_manager_module_path(obj_path), node, model.enums.SourceCodeType.MANAGER)

    return node


# XML -> Общий модуль
def parse_func_CommonModule(configuration, obj_path, obj, props, type_storage, ns):
    node = model.CommonModuleNode(
        parse_string(props, "Name", ns),
        parse_localized_string(configuration.store_lang.children, props, "Synonym", ns),
        parse_string(props, "Comment", ns),
        parse_bool(props, "Global", ns),
        parse_bool(props, "ClientManagedApplication", ns),
        parse_bool(props, "Server", ns),
        parse_bool(props, "ExternalConnection", ns),
        parse_bool(props, "ClientOrdinaryApplication", ns),
        parse_bool(props, "ServerCall", ns),
        parse_bool(props, "Privileged", ns),
        None
    )

    node.Module = model.LazySourceCode(get_module_path(obj_path), node, model.enums.SourceCodeType.MODULE)

    return node


# XML -> HTTP сервис
def parse_func_HTTPService(configuration, obj_path, obj, props, type_storage, ns):
    node = model.HTTPServiceNode(
        parse_string(props, "Name", ns),
        parse_localized_string(configuration.store_lang.children, props, "Synonym", ns),
        parse_string(props, "Comment", ns),
        parse_string(props, "RootURL", ns),
        parse_enum(props, "ReuseSessions", ns, model.enums.Use_DontUse_Auto),
        parse_int(props, "SessionMaxAge", ns),
    )

    node.Module = model.LazySourceCode(get_module_path(obj_path), node, model.enums.SourceCodeType.MODULE)

    return node

# XML -> Определяемый тип
def parse_func_DefinedType(configuration, obj_path, obj, props, type_storage, ns):
    parsed_type = parse_type(props, "Type", type_storage, ns)
    parsed_name = parse_string(props, "Name", ns)
    
    type_storage.register_defined_type(parsed_name, parsed_type)
    
    return model.DefinedTypeNode(
        parsed_name,
        parse_localized_string(configuration.store_lang.children, props, "Synonym", ns),
        parse_string(props, "Comment", ns),
        parsed_type,
    )

# Строит модель конфигурации по выгрузке из XML файлов
def xml_to_model(p):
    type_storage = model.TypeStorage()

    ns = {
        "md": "http://v8.1c.ru/8.3/MDClasses",
        "v8": "http://v8.1c.ru/8.1/data/core",
        "d": "http://v8.1c.ru/8.3/xcf/dumpinfo",
        "xr": "http://v8.1c.ru/8.3/xcf/readable",
    }

    # Загрузка узла конфигурации
    tree = ET.parse(os.path.join(p, "Configuration.xml"))
    mdo = tree.getroot()
    conf = mdo.find("md:Configuration", ns)
    props = conf.find("md:Properties", ns)
    root_children = conf.find("md:ChildObjects", ns)

    #========Загрузка языков========#
    languages_xml = get_dumped_objects(root_children, "Language", ns)
    languages = collect_languages(p, languages_xml, ns)
    #========//Загрузка языков========#


    #========Загрузка конфигурации========#
    configuration = model.RootNode(
        parse_string(props, "Name", ns),
        parse_localized_string(languages, props, "Synonym", ns),
        parse_string(props, "Comment", ns),
        parse_bool(props, "IncludeHelpInContents", ns),
        "TODO!!!",
        parse_enum(props, "ConfigurationExtensionCompatibilityMode", ns, model.enums.ConfigurationExtensionCompatibilityMode),
        parse_enum(props, "DefaultRunMode", ns, model.enums.DefaultRunMode),
        parse_string(props, "Vendor", ns),
        parse_string(props, "Version", ns),
        parse_string(props, "UpdateCatalogAddress", ns),
        parse_bool(props, "UseManagedFormInOrdinaryApplication", ns),
        parse_bool(props, "UseOrdinaryFormInManagedApplication", ns),
        parse_enum(props, "ScriptVariant", ns, model.enums.ScriptVariant),
    )
    configuration.ManagedApplicationModule = model.LazySourceCode(
        get_module_path(p, "ManagedApplicationModule.bsl"),
        configuration, 
        model.enums.SourceCodeType.MANAGED_APPLICATION_MODULE)
    configuration.SessionModule = model.LazySourceCode(
        get_module_path(p, "SessionModule.bsl"),
        configuration, 
        model.enums.SourceCodeType.SESSION_MODULE)
    configuration.ExternalConnectionModule = model.LazySourceCode(
        get_module_path(p, "ExternalConnectionModule.bsl"),
        configuration, 
        model.enums.SourceCodeType.EXTERNAL_CONNECTION_MODULE)

    for obj in languages:
        configuration.store_lang.append(obj)
    
    # Язык по умолчанию
    configuration.DefaultLanguage = parse_object(props, "DefaultLanguage", ns, configuration.store_lang)    
    #========//Загрузка конфигурации========#


    #========Загрузка определяемых типов========#
    defined_types_xml = get_dumped_objects(root_children, "DefinedType", ns)
    defined_types, _ = collect_objects(
        p, 
        configuration,
        "DefinedTypes",
        "DefinedType",
        defined_types_xml,
        parse_func_DefinedType,
        type_storage,
        ns
    )
    configuration.store_defined_type.set_from_dict(defined_types)
    #========//Загрузка определяемых типов========#


    #========Загрузка справочников========#
    catalogs_xml = get_dumped_objects(root_children, "Catalog", ns)
    catalogs, catalogs_props = collect_objects(
        p,
        configuration,
        "Catalogs",
        "Catalog",
        catalogs_xml,
        parse_func_Catalog,
        type_storage,
        ns
    )
    # Загрузка владельцев для справочника
    # Владельцами могут быть:
    # - Планы обмена;
    # - Справочники;
    # - Планы видов характеристик;
    # - Планы счетов;
    # - Планы видов расчета.
    for obj_name in catalogs:
        obj = catalogs[obj_name]
        obj.Owners = parse_multiple_objects(
            catalogs_props[obj_name],
            "Owners",
            ns,
            catalogs,
        )
    configuration.store_catalog.set_from_dict(catalogs)
    #========//Загрузка справочников========#


    #========Загрузка общих модулей========#
    common_modules_xml = get_dumped_objects(root_children, "CommonModule", ns)
    common_modules, _ = collect_objects(
        p,
        configuration,
        "CommonModules",
        "CommonModule",
        common_modules_xml,
        parse_func_CommonModule,
        type_storage,
        ns
    )
    configuration.store_commonmodule.set_from_dict(common_modules)
    #========//Загрузка общих модулей========#


    #========Загрузка HTTP сервисов========#
    http_services_xml = get_dumped_objects(root_children, "HTTPService", ns)
    http_services, _ = collect_objects(
        p,
        configuration,
        "HTTPServices",
        "HTTPService",
        http_services_xml,
        parse_func_HTTPService,
        type_storage,
        ns
    )
    configuration.store_http_service.set_from_dict(http_services)
    #========//Загрузка HTTP сервисов========#


    #========Загрузка подсистем========#
    subsystems_xml = get_dumped_objects(root_children, "Subsystem", ns)
    subsystems, _ = collect_objects(
        p,
        configuration,
        "Subsystems",
        "Subsystem",
        subsystems_xml,
        parse_func_Subsystem,
        type_storage,
        ns
    )
    configuration.store_subsystem.set_from_dict(subsystems)
    #========//Загрузка подсистем========#

    return configuration, type_storage
