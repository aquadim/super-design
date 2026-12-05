from lxml import etree
import os

# Возвращает пространства имён для объекта метаданных
def get_mdo_ns():
	return {
        "md": "http://v8.1c.ru/8.3/MDClasses",
        "v8": "http://v8.1c.ru/8.1/data/core",
        "d": "http://v8.1c.ru/8.3/xcf/dumpinfo",
        "xr": "http://v8.1c.ru/8.3/xcf/readable",
    }

# Создаёт элемент MetaDataObject
def new_mdo_xml(ns):
	return etree.Element("MetaDataObject", nsmap=ns)

# Создаёт xml элемент на основании узла
def new_node(mdo, node):
    return etree.SubElement(
        mdo,
        node.node_type.xml_mdo_name(),
        attrib={"uuid": str(node.uuid)}
    )

# Создаёт объект свойств
def add_properties_node(mdo):
    return etree.SubElement(mdo, "Properties")

# Преобразует в строку xml объект
def tostring(obj):
    return etree.tostring(obj, xml_declaration=True, encoding="UTF-8", pretty_print=True)

# Создаёт новый xml файл
def new_file(dir_path, name):
    return open(os.path.join(dir_path, name+".xml"), 'wb')