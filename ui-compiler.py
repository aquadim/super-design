import os
from lxml import etree
from pydoc import locate
import model

def add_property(obj, name, value):
    etree.SubElement(obj, "property", attrib={"name": name}).text = value

def grid_position(obj, col, row):
    layout = etree.SubElement(obj, "layout")
    add_property(layout, "column", str(col))
    add_property(layout, "row", str(row))

def qualifier_label(obj, label, col, row):
    lbl_c = etree.SubElement(obj, "child")
    lbl_o = etree.SubElement(
        lbl_c,
        "object",
        attrib={"class": "GtkLabel"}
    )
    add_property(lbl_o, "label", label)
    add_property(lbl_o, "justify", "left")
    add_property(lbl_o, "halign", "start")
    grid_position(lbl_o, col, row)

def add_single_css_class(obj, class_name):
    style_o = etree.SubElement(obj, "style")
    etree.SubElement(style_o, "class", attrib={"name": class_name})

def heading_label(text, object):
    child_label = etree.SubElement(object, "child")
    object_label = etree.SubElement(child_label, "object", attrib={"class": "GtkLabel"})
    etree.SubElement(object_label, "property", attrib={"name": "label"}).text = text
    etree.SubElement(object_label, "property", attrib={"name": "halign"}).text = "start"

def tab(label):
    child = etree.Element("child", attrib={"type": "tab"})
    object = etree.SubElement(child, "object", attrib={"class": "GtkLabel"})
    etree.SubElement(object, "property", attrib={"name": "label"}).text = label

    return child

def text_slot(label, bind):
    child = etree.Element("child")
    object = etree.SubElement(child, "object", attrib={"class": "GtkBox"})
    etree.SubElement(object, "property", attrib={"name": "orientation"}).text = "vertical"

    heading_label(label, object)

    entry_c = etree.SubElement(object, "child")
    etree.SubElement(entry_c, "object", attrib={"class": "GtkEntry", "id": bind})

    return child

def entry_and_dots(label, bind, entry_is_always_inactive):
    child = etree.Element("child")
    object = etree.SubElement(child, "object", attrib={"class": "GtkBox"})
    etree.SubElement(object, "property", attrib={"name": "orientation"}).text = "vertical"

    heading_label(label, object)

    # Коробка с вводом и кнопкой
    box_c = etree.SubElement(object, "child")
    box_o = etree.SubElement(box_c, "object", attrib={"class": "GtkBox", "id": bind})
    etree.SubElement(box_o, "property", attrib={"name": "orientation"}).text = "horizontal"

    # Поле ввода
    entry_c = etree.SubElement(box_o, "child")
    entry_o = etree.SubElement(entry_c, "object", attrib={"class": "GtkEntry"})
    add_property(entry_o, "hexpand", "true")
    add_single_css_class(entry_o, "dotentry-a")
    if entry_is_always_inactive:
        add_property(entry_o, "can-focus", "false")

    # Кнопка "..."
    btn_c = etree.SubElement(box_o, "child")
    btn_o = etree.SubElement(btn_c, "object", attrib={"class": "GtkButton"})
    etree.SubElement(btn_o, "property", attrib={"name": "label"}).text = "..."
    add_single_css_class(btn_o, "dotentry-b")

    return child, object

def code(src, bind, column, row):
    btn_c = etree.Element("child")
    btn_o = etree.SubElement(btn_c, "object", attrib={"class": "GtkButton", "id": bind})

    # Положение в сетке
    layout = etree.SubElement(btn_o, "layout")
    add_property(layout, "column", column)
    add_property(layout, "row", row)

    btn_box_c = etree.SubElement(btn_o, "child")
    btn_box_o = etree.SubElement(btn_box_c, "object", attrib={"class": "GtkBox"})
    add_property(btn_box_o, "orientation", "vertical")
    
    enum_member = model.enums.SourceCodeType[src]

    # Подпись кнопки
    lbl_c = etree.SubElement(btn_box_o, "child")
    lbl_o = etree.SubElement(lbl_c, "object", attrib={"class": "GtkLabel"})
    add_property(lbl_o, "label", enum_member.written())
    add_property(lbl_o, "wrap", "true")
    add_property(lbl_o, "justify", "center")

    # Помощь кнопки
    lbl_c = etree.SubElement(btn_box_o, "child")
    lbl_o = etree.SubElement(lbl_c, "object", attrib={"class": "GtkLabel"})
    add_property(lbl_o, "label", enum_member.help_info())
    add_property(lbl_o, "wrap", "true")
    add_property(lbl_o, "justify", "center")
    
    return btn_c
    
def enum(label, src, bind):
    box_c = etree.Element("child")
    box_o = etree.SubElement(box_c, "object", attrib={"class": "GtkBox"})
    add_property(box_o, "orientation", "vertical")
    
    # Подпись
    lbl_c = etree.SubElement(box_o, "child")
    lbl_o = etree.SubElement(lbl_c, "object", attrib={"class": "GtkLabel"})
    add_property(lbl_o, "label", label)
    add_property(lbl_o, "halign", "start")

    # Выпадающий список
    drp_c = etree.SubElement(box_o, "child")
    drp_o = etree.SubElement(drp_c, "object", attrib={"class": "GtkDropDown", "id": bind})
    model_p = etree.SubElement(drp_o, "property", attrib={"name": "model"})
    
    stringlist = etree.SubElement(model_p, "object", attrib={"class": "GtkStringList"})
    items_o = etree.SubElement(stringlist, "items")
    
    enum_type = locate("model.enums." + src)
    enum_items = list(enum_type)
    for item in enum_items:
        etree.SubElement(items_o, "item", attrib={"translatable": "yes"}).text = item.written()
    
    return box_c

def boolean(label, bind):
    child = etree.Element("child")
    object = etree.SubElement(child, "object", attrib={"class": "GtkCheckButton", "id": bind})
    etree.SubElement(object, "property", attrib={"name": "label"}).text = label

    return child

def spin_button(label, bind, min_value, max_value, step):
    child = etree.Element("child")
    object = etree.SubElement(child, "object", attrib={"class": "GtkBox"})
    etree.SubElement(object, "property", attrib={"name": "orientation"}).text = "vertical"

    heading_label(label, object)

    entry_c = etree.SubElement(object, "child")
    entry_o = etree.SubElement(entry_c, "object", attrib={"class": "GtkSpinButton", "id": bind})
    adjustment_p = etree.SubElement(entry_o, "property", attrib={"name": "adjustment"})
    adjustment_o = etree.SubElement(adjustment_p, "object", attrib={"class": "GtkAdjustment"})

    if min_value != None:
        etree.SubElement(adjustment_o, "property", attrib={"name": "lower"}).text = min_value
    if max_value != None:
        etree.SubElement(adjustment_o, "property", attrib={"name": "upper"}).text = max_value
    if step == None:
        step = "1.0"
    etree.SubElement(adjustment_o, "property", attrib={"name": "step-increment"}).text = step

    return child

# Список объектов
def objects_list(label, bind):
    child = etree.Element("child")
    object = etree.SubElement(child, "object", attrib={"class": "GtkBox"})
    etree.SubElement(object, "property", attrib={"name": "orientation"}).text = "vertical"

    heading_label(label, object)

    frame_c = etree.SubElement(object, "child")
    frame_o = etree.SubElement(frame_c, "object", attrib={"class": "GtkFrame"})

    # Коробка со списком и кнопкой "..."
    box_c = etree.SubElement(frame_o, "child")
    box_o = etree.SubElement(box_c, "object", attrib={"class": "GtkBox", "id": bind})
    etree.SubElement(box_o, "property", attrib={"name": "orientation"}).text = "horizontal"

    # Список выбранных объектов
    sw_column_view_c = etree.SubElement(box_o, "child")
    sw_column_view_o = etree.SubElement(sw_column_view_c, "object", attrib={"class": "GtkScrolledWindow"})
    add_property(sw_column_view_o, "height-request", "256")

    column_view_c = etree.SubElement(sw_column_view_o, "child")
    column_view_o = etree.SubElement(column_view_c, "object", attrib={"class": "GtkColumnView"})
    add_property(column_view_o, "hexpand", "true")

    # Кнопка "..."
    btn_c = etree.SubElement(box_o, "child")
    btn_o = etree.SubElement(btn_c, "object", attrib={"class": "GtkButton"})
    etree.SubElement(btn_o, "property", attrib={"name": "label"}).text = "..."

    return child

def attributes():
    child = etree.Element("child")
    object = etree.SubElement(child, "object", attrib={"class": "GtkBox"})
    add_property(object, "orientation", "vertical")
    heading_label("Реквизиты", object)

    # Рамка
    frame_c = etree.SubElement(object, "child")
    frame_o = etree.SubElement(frame_c, "object", attrib={"class": "GtkFrame"})

    # Командная панель + окна
    box_c = etree.SubElement(frame_o, "child")
    box_o = etree.SubElement(box_c, "object", attrib={"class": "GtkBox"})
    add_property(box_o, "orientation", "vertical")

    # Командная панель
    command_bar_c = etree.SubElement(box_o, "child")
    command_bar_o = etree.SubElement(command_bar_c, "object", attrib={"class": "GtkBox"})
    add_property(command_bar_o, "orientation", "horizontal")
    add_property(command_bar_o, "spacing", "8")
    add_single_css_class(command_bar_o, "p-3")

    # "Добавить реквизит"
    add_btn_c = etree.SubElement(command_bar_o, "child")
    add_btn_o = etree.SubElement(add_btn_c, "object", attrib={"class": "GtkButton", "id": "add-attr"})
    add_property(add_btn_o, "icon-name", "list-add")
    add_property(add_btn_o, "tooltip-text", "Добавить реквизит")

    # "Удалить реквизит"
    del_btn_c = etree.SubElement(command_bar_o, "child")
    del_btn_o = etree.SubElement(del_btn_c, "object", attrib={"class": "GtkButton", "id": "del-attr"})
    add_property(del_btn_o, "icon-name", "list-remove")
    add_property(del_btn_o, "tooltip-text", "Удалить реквизит")

    # Панель с двумя окнами
    paned_c = etree.SubElement(box_o, "child")
    paned_o = etree.SubElement(paned_c, "object", attrib={"class": "GtkPaned"})
    add_property(paned_o, "orientation", "horizontal")

    # Список реквизитов
    start_child = etree.SubElement(paned_o, "property", attrib={"name": "start-child"})
    sw_list = etree.SubElement(start_child, "object", attrib={"class": "GtkScrolledWindow", "id": "attributes"})
    add_property(sw_list, "width-request", "256")
    add_property(sw_list, "height-request", "512")

    # Свойства выбранного реквизита
    end_child = etree.SubElement(paned_o, "property", attrib={"name": "end-child"})
    sw_props = etree.SubElement(end_child, "object", attrib={"class": "GtkScrolledWindow", "id": "properties"})
    add_property(sw_props, "width-request", "256")
    add_property(sw_props, "height-request", "512")

    return child

def type_selector(label, bind):
    child, box = entry_and_dots(label, bind, True)

    #---Квалификаторы строки---#
    string_qualifiers_c = etree.SubElement(box, "child")
    string_qualifiers_o = etree.SubElement(
        string_qualifiers_c,
        "object",
        attrib={"class": "GtkGrid"}
    )
    add_property(string_qualifiers_o, "column-spacing", "8")
    add_property(string_qualifiers_o, "row-spacing", "8")
    # Подписи
    qualifier_label(string_qualifiers_o, "Длина", 1, 1)
    qualifier_label(string_qualifiers_o, "Допустимая длина", 1, 2)
    qualifier_label(string_qualifiers_o, "Неограниченная длина", 1, 3)


    return child

def main():
    files = os.listdir("./ui/properties/")
    for f in files:
        if f.find(".compiled.ui") > -1:
            continue

        compiled_fname = "./ui/properties/"+f.replace(".ui", ".compiled.ui")
        et = etree.parse("./ui/properties/"+f)
        slots = et.findall(".//slot")

        for s in slots:
            slot_type = s.get("type")
            parent = s.getparent()

            if slot_type == "text":
                # Текстовое поле
                to_replace = text_slot(s.get("label"), s.get("bind"))
            
            elif slot_type == "tab":
                # Вкладка
                to_replace = tab(s.get("label"))

            elif slot_type == "localised":
                # Локализованная строка
                to_replace, _ = entry_and_dots(s.get("label"), s.get("bind"), False)

            elif slot_type == "code":
                # Код
                to_replace = code(s.get("src"), s.get("bind"), s.get("col"), s.get("row"))

            elif slot_type == "enum":
                # Перечисление
                to_replace = enum(s.get("label"), s.get("src"), s.get("bind"))
            
            elif slot_type == "object":
                # Объект конфигурации
                to_replace, _ = entry_and_dots(s.get("label"), s.get("bind"), True)
            
            elif slot_type == "type":
                to_replace = type_selector(s.get("label"), s.get("bind"))
            
            elif slot_type == "objects-list":
                # Список объектов
                to_replace = objects_list(s.get("label"), s.get("bind"))

            elif slot_type == "bool":
                # Булево
                to_replace = boolean(s.get("label"), s.get("bind"))
            
            elif slot_type == "num":
                # Число
                to_replace = spin_button(
                    s.get("label"),
                    s.get("bind"),
                    s.get("min"),
                    s.get("max"),
                    s.get("step"),
                )
            
            elif slot_type == "attributes":
                # Реквизиты
                to_replace = attributes()
            
            parent.replace(s, to_replace)

        sections = et.findall(".//section")
        for s in sections:

            section_c = etree.Element("child")
            section_o = etree.SubElement(section_c, "object", attrib={"class": "GtkScrolledWindow"})
            
            page_c = etree.SubElement(section_o, "child")
            page_o = etree.SubElement(page_c, "object", attrib={"class": "GtkBox"})
            add_property(page_o, "orientation", "vertical")
            add_property(page_o, "spacing", "8")
            
            # css (.p-3)
            add_single_css_class(page_o, "p-3")

            # Имя вкладки
            tab_c = etree.Element("child", attrib={"type": "tab"})
            lbl_o = etree.SubElement(tab_c, "object", attrib={"class": "GtkLabel"})
            add_property(lbl_o, "label", s.get("tab-name"))

            notebook = s.getparent()
            notebook.replace(s, section_c)

            # Вставка имени вкладки
            insert_index = notebook.index(section_c) + 1
            notebook.insert(insert_index, tab_c)
            
            for child in list(s):
                page_o.append(child)

        sections_frame = et.findall(".//section-frame")
        for s in sections_frame:
            section_c = etree.Element("child")
            section_o = etree.SubElement(section_c, "object", attrib={"class": "GtkFrame"})
            add_single_css_class(section_o, "p-2")
            
            page_c = etree.SubElement(section_o, "child")
            page_o = etree.SubElement(page_c, "object", attrib={"class": "GtkBox"})
            add_property(page_o, "orientation", "vertical")
            add_property(page_o, "spacing", "8")

            # Имя группы
            lbl_c = etree.SubElement(page_o, "child")
            lbl_o = etree.SubElement(lbl_c, "object", attrib={"class": "GtkLabel"})
            add_property(lbl_o, "label", s.get("tab-name"))
            add_property(lbl_o, "halign", "start")

            notebook = s.getparent()
            notebook.replace(s, section_c)
            
            for child in list(s):
                page_o.append(child)
        
        
        with open(compiled_fname, "wb") as f:
            f.write(etree.tostring(
                et, 
                encoding='utf-8',
                pretty_print=True,
                xml_declaration=True
            ))


if __name__=="__main__":
    main()