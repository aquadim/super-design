import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, GObject, Gio
import widgets
import model
from widgets.Helpers import get_name_factory, create_gio_tree_model

# Текст с привязкой свойств GObject
# Привязывается к GtkEntry
class BindText:
    def __init__(self, prop_name, obj, value):
        self.prop_name = prop_name
        self.obj = obj
        self.value = value
        self.binding = None
    
    def bind(self, builder, app):
        w = builder.get_object(self.prop_name)
        buf = Gtk.EntryBuffer.new(self.value, -1)
        w.set_buffer(buf)
        self.binding = w.bind_property('text', self.obj, self.prop_name, GObject.BindingFlags.SYNC_CREATE)

    def unbind(self):
        self.binding.unbind()

# Локализованная строка
# Привязывается к контейнеру (GtkBox)
class Localised:
    def __init__(self, prop_name, obj, languages_store_node, is_big=False):
        self.prop_name = prop_name
        self.obj = obj
        self.languages_store_node = languages_store_node

        self.entry = None
        self.window = None
        self.btn = None
        
        self.is_big = is_big
        self.signal_id = 0
    
    # Функция обратного вызова для обновления значения в поле ввода
    def update_callback(self, new_value):
        setattr(self.obj, self.prop_name, new_value)

        entry_text = "; ".join(list(new_value.values()))
        self.entry.set_text(entry_text)

        if self.window != None:
            self.window.close()
        self.window = None
    
    def cancel_callback(self):
        self.window.close()
        self.window = None
    
    def bind(self, builder, app):
        def on_clicked(src):
            if self.window == None:
                self.window = widgets.get_localised_string_editor(
                    getattr(self.obj, self.prop_name, {}),
                    app.configuration.store_lang,
                    self.is_big,
                    self.update_callback,
                    self.cancel_callback
                )
            self.window.present()

        box = builder.get_object(self.prop_name)
        self.entry = box.get_first_child()
        self.btn = self.entry.get_next_sibling()
        
        self.update_callback(getattr(self.obj, self.prop_name, {}))
        self.signal_id = self.btn.connect("clicked", on_clicked)

    def unbind(self):
        self.btn.disconnect(self.signal_id)

# Просто текст
# Привязывается к GtkEntry
class Text:
    def __init__(self, prop_name, obj, value):
        self.prop_name = prop_name
        self.obj = obj
        self.value = value
        self.signal_id = 0
        self.entry = None
    
    def bind(self, builder, app):
        def on_focus_change(src, ex):
            setattr(self.obj, self.prop_name, src.get_buffer().get_text())
        self.entry = builder.get_object(self.prop_name)
        buf = Gtk.EntryBuffer.new(self.value, -1)
        self.entry.set_buffer(buf)
        self.signal_id = self.entry.connect("notify::has-focus", on_focus_change)

    def unbind(self):
        self.entry.disconnect(self.signal_id)

# Исходный код
# Привязывается к GtkButton
class SourceCode():
    def __init__(self, prop_name, obj, value):
        self.prop_name = prop_name
        self.obj = obj
        self.value = value
        self.signal_id = 0
        self.btn = None

    def bind(self, builder, app):
        def on_click(src, value):
            app.open_code(value)
        self.btn = builder.get_object(self.prop_name)
        self.signal_id = self.btn.connect("clicked", on_click, self.value)

    def unbind(self):
        self.btn.disconnect(self.signal_id)

# Перечисление
# Пока никуда не привязывается
class Enum:
    def __init__(self, prop_name, obj, value):
        self.prop_name = prop_name
        self.obj = obj
        self.value = value
        self.signal_id = 0
        self.dropdown = None
    
    def on_selected(self, src, _):
        selected_pos = src.get_selected()
        enum_type = type(getattr(self.obj, self.prop_name))
        setattr(self.obj, self.prop_name, list(enum_type)[selected_pos])
    
    def bind(self, builder, app):
        self.dropdown = builder.get_object(self.prop_name)

        # Установка изначального значения
        member = getattr(self.obj, self.prop_name)
        self.dropdown.set_selected(member.value)

        self.signal_id = self.dropdown.connect("notify::selected", self.on_selected)

    def unbind(self):
        self.dropdown.disconnect(self.signal_id)

# Объект конфигурации
class Object:
    def __init__(self, prop_name, obj, value, storage_node, non_null):
        self.prop_name = prop_name
        self.obj = obj
        self.value = value
        self.storage_node = storage_node
        self.entry = None
        self.btn = None
        self.window = None
        self.non_null = non_null
        self.signal_id = 0
    
    # Функция обратного вызова для обновления значения
    def update_callback(self, new_value):
        if new_value != None and new_value.node_type == model.NodeType.STORAGE:
            return
        setattr(self.obj, self.prop_name, new_value)
        if new_value == None:
            self.entry.set_text("<не выбрано>")
        else:
            self.entry.set_text(new_value._Name)
        if self.window != None:
            self.window.close()
        self.window = None
    
    def cancel_callback(self):
        self.window.close()
        self.window = None
    
    def on_clicked(self, src):
        if self.window != None:
            self.window.activate()
        else:
            self.window = widgets.get_single_object_selector(
                self.storage_node,
                self.non_null,
                self.update_callback, 
                self.cancel_callback
            )
            self.window.present()
    
    def bind(self, builder, app):
        box = builder.get_object(self.prop_name)
        self.entry = box.get_first_child()
        self.btn = self.entry.get_next_sibling()
        
        self.update_callback(self.value)
        self.signal_id = self.btn.connect("clicked", self.on_clicked)

    def unbind(self):
        self.btn.disconnect(self.signal_id)

class ObjectsList:
    def __init__(self, prop_name, obj, value, storage_node):
        self.prop_name = prop_name
        self.obj = obj
        self.storage_node = storage_node
        self.display_data = Gio.ListStore.new(model.Node)
        
        self.column_view = None
        self.window = None
        self.btn = None
        
        self.signal_id = 0
    
    def update_callback(self, new_value):
        setattr(self.obj, self.prop_name, new_value)
        self.display_data.remove_all()
        self.display_data.splice(0,0,new_value)
        if self.window != None:
            self.window.close()
            self.window = None
    
    def validate_callback(self, selected_nodes):
        return (True,None)
    
    def cancel_callback(self):
        self.window.close()
        self.window = None

    def on_clicked(self, src):
        if self.window == None:
            self.window = widgets.get_multiple_object_selector(
                self.storage_node,
                getattr(self.obj, self.prop_name),
                self.update_callback, 
                self.validate_callback,
                self.cancel_callback
            )
        self.window.present()
    
    def bind(self, builder, app):
        # Получение виджетов
        box = builder.get_object(self.prop_name)
        sw = box.get_first_child()
        self.column_view = sw.get_first_child()
        self.btn = sw.get_next_sibling()
        
        # Создание колонки "Имя"
        col_name = Gtk.ColumnViewColumn(title="Имя", factory=get_name_factory(False))
        col_name.set_expand(True)
        self.column_view.append_column(col_name)

        # Данные
        self.display_data.splice(0,0,getattr(self.obj, self.prop_name))

        tree_model = Gtk.TreeListModel.new(
            root = self.display_data,
            passthrough = False,
            autoexpand = True,
            create_func = create_gio_tree_model,
            user_data = None
        )
        selection = Gtk.SingleSelection(model=tree_model)
        self.column_view.set_model(selection)

        self.signal_id = self.btn.connect("clicked", self.on_clicked)
    
    def unbind(self):
        self.btn.disconnect(self.signal_id)

# Для списка владельцев справочников добавляем проверку что в списке
# выбранного не находится сам же справочник
class CatalogOwnersList(ObjectsList):
    def __init__(self, obj, value, storage_node):
        super().__init__("Owners", obj, value, storage_node)
    
    def validate_callback(self, selected_nodes):
        if self.obj in selected_nodes:
            return (
                False,
                f"Справочник {self.obj._Name} не может быть владельцем самого себя.\n"
                f"Снимите выделение с объекта «{self.obj._Name}» и повторите попытку."
            )
        else:
            return (True, None)

# Булево
# Привязывается к GtkCheckBox
class Bool:
    def __init__(self, prop_name, obj, value):
        self.prop_name = prop_name
        self.obj = obj
        self.value = value

        self.checkbutton = None
        self.signal_id = 0
    
    def bind(self, builder, app):
        def on_activate(src, ex):
            setattr(self.obj, self.prop_name, src.get_active())
        self.checkbutton = builder.get_object(self.prop_name)
        self.checkbutton.set_active(self.value)
        self.signal_id = self.checkbutton.connect("activate", on_activate)

    def unbind(self):
        self.checkbutton.disconnect(self.signal_id)

# Число
# Привязывается к GtkSpinButton
class Num:
    def __init__(self, prop_name, obj, value):
        self.prop_name = prop_name
        self.obj = obj
        self.value = value

        self.spin_button = None
        
        self.signal_id = 0
    
    def bind(self, builder, app):
        def on_activate(src):
            setattr(self.obj, self.prop_name, src.get_value())
        self.spin_button = builder.get_object(self.prop_name)
        self.spin_button.set_value(self.value)
        self.signal_id = self.spin_button.connect("value-changed", on_activate)

    def unbind(self):
        self.spin_button.disconnect(self.signal_id)

class AttributeSelectedEventData:
    __slots__ = ("app",)
    def __init__(self, app):
        self.app = app

# Свойство реквизитов
class Attributes:
    def __init__(self, obj, default_value):
        self.obj = obj
        self.value = default_value
        
        self.builder_for_attribute = None
        
        # Свойства, которые были выбраны в прошлый раз
        # Необходимо для очистки обработчиков сигналов и привязок данных для работы
        # с новым выбранным реквизитом
        self.old_properties = [] 

    def on_attribute_selected(self, view, pos, ev_data):
        selection_model = view.get_model()
        row = selection_model.get_selected_item()
        if row == None:
            return
        attribute = row.get_item()
        self.bind_properties_of_selected_attribute(attribute, ev_data.app)

    def bind_properties_of_selected_attribute(self, attribute, app):
        # Отвязка существующих привязок данных
        for p in self.old_properties:
            p.unbind()

        # Привязка новых данных
        attribute_properties = attribute.get_properties(app.configuration)
        for p in attribute_properties:
            p.bind(self.builder_for_attribute, app)

        self.old_properties = attribute_properties

    def bind(self, builder, app):
        w1 = builder.get_object("attributes")
        w2 = builder.get_object("properties")

        # Управление списком реквизитов
        # Колонка "Имя"
        col_name = Gtk.ColumnViewColumn(title="Имя", factory=get_name_factory(False))
        col_name.set_expand(True)

        # Заполнение данными
        tree_model = Gtk.TreeListModel.new(
            root = self.value,
            passthrough = False,
            autoexpand = True,
            create_func = create_gio_tree_model,
            user_data = None
        )
        selection = Gtk.SingleSelection(model=tree_model)
        
        col_view = Gtk.ColumnView()
        col_view.append_column(col_name)
        col_view.set_single_click_activate(True)
        col_view.set_model(selection)
        col_view.connect(
            "activate",
            self.on_attribute_selected,
            AttributeSelectedEventData(app)
        )

        w1.set_child(col_view)

        # Управление свойствами одного реквизита
        self.builder_for_attribute = Gtk.Builder.new_from_resource(
            "/com/super/design/ui/properties/AttributeProperties.compiled.ui"
        )
        prop_view = self.builder_for_attribute.get_object("attribute-properties")
        w2.set_child(prop_view)

        # Привязка данных изначально выбранного реквизита
        self.bind_properties_of_selected_attribute(self.value[0], app)
    
    def unbind(self):
        # Реализация не требуется
        pass

class ObjType:
    def __init__(self, prop_name, obj, value):
        self.prop_name = prop_name
        self.obj = obj
        self.value = value
        
        self.entry = None
        self.window = None
        self.btn = None
        
        self.signal_id = 0

    def set_entry_text(self, new_text):
        self.entry.set_text(new_text)
    
    def update_callback(self, new_value):
        setattr(self.obj, self.prop_name, new_value)
        self.display_data.remove_all()
        self.display_data.splice(0,0,new_value)
        if self.window != None:
            self.window.close()
            self.window = None
    
    def validate_callback(self, selected_nodes):
        return (True,None)
    
    def cancel_callback(self):
        self.window.close()
        self.window = None

    def on_clicked(self, src):
        if self.window == None:
            self.window = widgets.get_multiple_object_selector(
                self.storage_node,
                getattr(self.obj, self.prop_name),
                self.update_callback, 
                self.validate_callback,
                self.cancel_callback
            )
        self.window.present()
    
    def bind(self, builder, app):
        # Получение виджетов
        # def on_clicked(src):
        #     if self.window == None:
        #         self.window = widgets.get_localised_string_editor(
        #             getattr(self.obj, self.prop_name, {}),
        #             app.configuration.store_lang,
        #             self.is_big,
        #             self.update_callback,
        #             self.cancel_callback
        #         )
        #     self.window.present()

        box = builder.get_object(self.prop_name)
        self.entry = box.get_first_child()
        self.btn = self.entry.get_next_sibling()
        
        self.set_entry_text(self.value.nice_name())
        # self.signal_id = self.btn.connect("clicked", on_clicked)
        # sw = box.get_first_child()
        # self.column_view = sw.get_first_child()
        # self.btn = sw.get_next_sibling()
        
        # # Создание колонки "Имя"
        # col_name = Gtk.ColumnViewColumn(title="Имя", factory=get_name_factory(False))
        # col_name.set_expand(True)
        # self.column_view.append_column(col_name)

        # # Данные
        # self.display_data.splice(0,0,getattr(self.obj, self.prop_name))

        # tree_model = Gtk.TreeListModel.new(
        #     root = self.display_data,
        #     passthrough = False,
        #     autoexpand = True,
        #     create_func = create_gio_tree_model,
        #     user_data = None
        # )
        # selection = Gtk.SingleSelection(model=tree_model)
        # self.column_view.set_model(selection)

        # self.signal_id = self.btn.connect("clicked", self.on_clicked)
    
    def unbind(self):
        pass

# Свойство состава подсистемы
class SubsystemContentProperty():
    def __init__(self, category, obj, prop_name, default_value):
        super().__init__(category, obj, prop_name, default_value)

    def build_gtk_widget(self, root_node, app):
        sw = widgets.get_subsystem_content_tree(
            root_node,
            self.obj,
            self.value,
            app.id_to_binding)
        return sw