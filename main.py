import sys
import os
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *


class Serializable:
    def save(self, stream):
        raise NotImplementedError

    def load(self, data):
        raise NotImplementedError

    def get_type(self):
        raise NotImplementedError


class GraphicObject(Serializable):
    def __init__(self, pos, color):
        self.position = pos
        self.color = color
        self.selected = False

    def draw(self, painter):
        pass

    def contains(self, point):
        return False

    def move(self, dx, dy, bounds):
        self.position += QPoint(dx, dy)
        self._ensure_inside(bounds)

    def move_to(self, new_position):
        self.position = new_position

    def resize(self, dw, dh, bounds):
        pass

    def set_color(self, color):
        self.color = color

    def get_width(self):
        return 0

    def get_height(self):
        return 0

    def _ensure_inside(self, bounds):
        if self.position.x() < bounds.left():
            self.position.setX(bounds.left())
        if self.position.y() < bounds.top():
            self.position.setY(bounds.top())
        if self.position.x() + self.get_width() > bounds.right():
            self.position.setX(bounds.right() - self.get_width())
        if self.position.y() + self.get_height() > bounds.bottom():
            self.position.setY(bounds.bottom() - self.get_height())

    def is_group(self):
        return False

    def add(self, obj):
        raise NotImplementedError("Not supported")

    def remove(self, obj):
        raise NotImplementedError("Not supported")

    def get_children(self):
        raise NotImplementedError("Not supported")


class Shape(GraphicObject):
    def __init__(self, pos, size, color):
        super().__init__(pos, color)
        self.size = size

    def resize(self, dw, dh, bounds):
        self.size += QSize(dw, dh)
        if self.size.width() < 5:
            self.size.setWidth(5)
        if self.size.height() < 5:
            self.size.setHeight(5)
        self._ensure_inside(bounds)

    def get_width(self):
        return self.size.width()

    def get_height(self):
        return self.size.height()


class Rectangle(Shape):
    def __init__(self, pos, size, color):
        super().__init__(pos, size, color)

    def draw(self, painter):
        painter.setBrush(self.color)
        if self.selected:
            painter.setPen(QPen(Qt.red, 2, Qt.DashLine))
        else:
            painter.setPen(QPen(Qt.black, 1))
        painter.drawRect(QRect(self.position, self.size))

    def contains(self, point):
        return QRect(self.position, self.size).contains(point)

    def get_type(self):
        return "Rectangle"

    def save(self, stream):
        stream.write(f"{self.get_type()} {self.position.x()} {self.position.y()} "
                     f"{self.size.width()} {self.size.height()} "
                     f"{self.color.name()} {1 if self.selected else 0}\n")

    def load(self, data):
        parts = data.split()
        self.position = QPoint(int(parts[1]), int(parts[2]))
        self.size = QSize(int(parts[3]), int(parts[4]))
        self.color = QColor(parts[5])
        self.selected = (parts[6] == "1")


class Square(Rectangle):
    def __init__(self, pos, side, color):
        super().__init__(pos, QSize(side, side), color)

    def get_type(self):
        return "Square"


class Ellipse(Shape):
    def __init__(self, pos, size, color):
        super().__init__(pos, size, color)

    def draw(self, painter):
        painter.setBrush(self.color)
        if self.selected:
            painter.setPen(QPen(Qt.red, 2, Qt.DashLine))
        else:
            painter.setPen(QPen(Qt.black, 1))
        painter.drawEllipse(QRect(self.position, self.size))

    def contains(self, point):
        return QRect(self.position, self.size).contains(point)

    def get_type(self):
        return "Ellipse"

    def save(self, stream):
        stream.write(f"{self.get_type()} {self.position.x()} {self.position.y()} "
                     f"{self.size.width()} {self.size.height()} "
                     f"{self.color.name()} {1 if self.selected else 0}\n")

    def load(self, data):
        parts = data.split()
        self.position = QPoint(int(parts[1]), int(parts[2]))
        self.size = QSize(int(parts[3]), int(parts[4]))
        self.color = QColor(parts[5])
        self.selected = (parts[6] == "1")


class Circle(Ellipse):
    def __init__(self, pos, radius, color):
        super().__init__(pos, QSize(radius * 2, radius * 2), color)

    def get_type(self):
        return "Circle"


class Triangle(Shape):
    def __init__(self, pos, size, color):
        super().__init__(pos, size, color)

    def draw(self, painter):
        painter.setBrush(self.color)
        if self.selected:
            painter.setPen(QPen(Qt.red, 2, Qt.DashLine))
        else:
            painter.setPen(QPen(Qt.black, 1))

        p1 = self.position
        p2 = QPoint(self.position.x() + self.size.width(), self.position.y())
        p3 = QPoint(self.position.x() + self.size.width() // 2,
                    self.position.y() + self.size.height())

        polygon = QPolygon([p1, p2, p3])
        painter.drawPolygon(polygon)

    def contains(self, point):
        p1 = self.position
        p2 = QPoint(self.position.x() + self.size.width(), self.position.y())
        p3 = QPoint(self.position.x() + self.size.width() // 2,
                    self.position.y() + self.size.height())

        polygon = QPolygon([p1, p2, p3])
        return polygon.containsPoint(point, Qt.OddEvenFill)

    def get_type(self):
        return "Triangle"

    def save(self, stream):
        stream.write(f"{self.get_type()} {self.position.x()} {self.position.y()} "
                     f"{self.size.width()} {self.size.height()} "
                     f"{self.color.name()} {1 if self.selected else 0}\n")

    def load(self, data):
        parts = data.split()
        self.position = QPoint(int(parts[1]), int(parts[2]))
        self.size = QSize(int(parts[3]), int(parts[4]))
        self.color = QColor(parts[5])
        self.selected = (parts[6] == "1")


class Line(GraphicObject):
    def __init__(self, start, end, color):
        super().__init__(start, color)
        self.end_point = end

    def draw(self, painter):
        if self.selected:
            painter.setPen(QPen(Qt.red, 2, Qt.DashLine))
        else:
            painter.setPen(QPen(self.color, 2))
        painter.drawLine(self.position, self.end_point)

    def contains(self, point):
        tolerance = 5
        rect = QRect(self.position, self.end_point).normalized()
        rect.adjust(-tolerance, -tolerance, tolerance, tolerance)
        return rect.contains(point)

    def move(self, dx, dy, bounds):
        self.position += QPoint(dx, dy)
        self.end_point += QPoint(dx, dy)
        self._ensure_inside(bounds)

    def move_to(self, new_position):
        delta = new_position - self.position
        self.position = new_position
        self.end_point += delta

    def resize(self, dw, dh, bounds):
        self.end_point += QPoint(dw, dh)
        self._ensure_inside(bounds)

    def get_end_point(self):
        return self.end_point

    def set_end_point(self, end):
        self.end_point = end

    def get_width(self):
        return abs(self.end_point.x() - self.position.x())

    def get_height(self):
        return abs(self.end_point.y() - self.position.y())

    def get_type(self):
        return "Line"

    def save(self, stream):
        stream.write(f"{self.get_type()} {self.position.x()} {self.position.y()} "
                     f"{self.end_point.x()} {self.end_point.y()} "
                     f"{self.color.name()} {1 if self.selected else 0}\n")

    def load(self, data):
        parts = data.split()
        self.position = QPoint(int(parts[1]), int(parts[2]))
        self.end_point = QPoint(int(parts[3]), int(parts[4]))
        self.color = QColor(parts[5])
        self.selected = (parts[6] == "1")


class Group(GraphicObject):
    def __init__(self):
        super().__init__(QPoint(0, 0), QColor("gray"))
        self.children = []
        self.group_size = QSize(0, 0)
        self.relative_positions = []

    def _update_bounds(self):
        if not self.children:
            self.group_size = QSize(0, 0)
            self.position = QPoint(0, 0)
            self.relative_positions = []
            return

        min_x = float('inf')
        min_y = float('inf')
        max_x = float('-inf')
        max_y = float('-inf')

        for child in self.children:
            child_pos = child.position
            child_width = child.get_width()
            child_height = child.get_height()

            min_x = min(min_x, child_pos.x())
            min_y = min(min_y, child_pos.y())
            max_x = max(max_x, child_pos.x() + child_width)
            max_y = max(max_y, child_pos.y() + child_height)

        self.position = QPoint(min_x, min_y)
        self.group_size = QSize(max_x - min_x, max_y - min_y)
        self._update_relative_positions()

    def _update_relative_positions(self):
        self.relative_positions = []
        for child in self.children:
            self.relative_positions.append(child.position - self.position)

    def _move_children_to_relative_positions(self):
        for i, child in enumerate(self.children):
            if i < len(self.relative_positions):
                new_pos = self.position + self.relative_positions[i]
                child.move_to(new_pos)

    def add(self, obj):
        self.children.append(obj)
        # ОБНОВЛЯЕМ относительные позиции сразу при добавлении
        self._update_bounds()

    def remove(self, obj):
        if obj in self.children:
            index = self.children.index(obj)
            self.children.remove(obj)
            if index < len(self.relative_positions):
                del self.relative_positions[index]
            self._update_bounds()

    def get_children(self):
        return self.children.copy()

    def is_group(self):
        return True

    def draw(self, painter):
        for child in self.children:
            child.draw(painter)

        if self.selected:
            painter.setBrush(Qt.NoBrush)
            painter.setPen(QPen(Qt.darkGray, 2, Qt.DashLine))
            painter.drawRect(QRect(self.position, self.group_size))

            painter.setPen(QPen(Qt.darkBlue))
            painter.drawText(self.position.x(), self.position.y() - 5, "Group")

    def contains(self, point):
        if not QRect(self.position, self.group_size).contains(point):
            return False

        for child in self.children:
            if child.contains(point):
                return True
        return False

    def move(self, dx, dy, bounds):
        new_pos = self.position + QPoint(dx, dy)

        # ПРОВЕРКА ГРАНИЦ для всей группы
        if new_pos.x() < bounds.left():
            new_pos.setX(bounds.left())
        if new_pos.y() < bounds.top():
            new_pos.setY(bounds.top())
        if new_pos.x() + self.group_size.width() > bounds.right():
            new_pos.setX(bounds.right() - self.group_size.width())
        if new_pos.y() + self.group_size.height() > bounds.bottom():
            new_pos.setY(bounds.bottom() - self.group_size.height())

        self.position = new_pos
        self._move_children_to_relative_positions()

    def resize(self, dw, dh, bounds):
        if self.group_size.width() <= 0 or self.group_size.height() <= 0:
            return

        new_width = max(20, self.group_size.width() + dw)
        new_height = max(20, self.group_size.height() + dh)

        # ПРОВЕРКА ГРАНИЦ при ресайзе
        if self.position.x() + new_width > bounds.right():
            new_width = bounds.right() - self.position.x()
        if self.position.y() + new_height > bounds.bottom():
            new_height = bounds.bottom() - self.position.y()

        if new_width < 20 or new_height < 20:
            return

        scale_x = new_width / self.group_size.width()
        scale_y = new_height / self.group_size.height()

        # МАСШТАБИРУЕМ все объекты в группе
        for i, child in enumerate(self.children):
            if i < len(self.relative_positions):
                relative_pos = self.relative_positions[i]
                new_child_pos = QPoint(
                    self.position.x() + relative_pos.x() * scale_x,
                    self.position.y() + relative_pos.y() * scale_y
                )
                child.move_to(new_child_pos)

                # Масштабируем размеры для Shape объектов
                if isinstance(child, Shape):
                    new_size = QSize(
                        max(5, int(child.size.width() * scale_x)),
                        max(5, int(child.size.height() * scale_y))
                    )
                    child.size = new_size
                # Масштабируем линии
                elif isinstance(child, Line):
                    line_start = child.position
                    line_end = child.end_point
                    relative_start = line_start - self.position
                    relative_end = line_end - self.position

                    new_start = self.position + QPoint(relative_start.x() * scale_x, relative_start.y() * scale_y)
                    new_end = self.position + QPoint(relative_end.x() * scale_x, relative_end.y() * scale_y)

                    child.move_to(new_start)
                    child.end_point = new_end

        self.group_size = QSize(new_width, new_height)
        self._update_relative_positions()

    def set_color(self, color):
        super().set_color(color)
        for child in self.children:
            child.set_color(color)

    def move_to(self, new_position):
        self.position = new_position
        self._move_children_to_relative_positions()

    def get_width(self):
        return self.group_size.width()

    def get_height(self):
        return self.group_size.height()

    def get_type(self):
        return "Group"

    def save(self, stream):
        stream.write(f"{self.get_type()} {self.position.x()} {self.position.y()} "
                     f"{self.group_size.width()} {self.group_size.height()} "
                     f"{self.color.name()} {1 if self.selected else 0} "
                     f"{len(self.children)}\n")

        for child in self.children:
            child.save(stream)

    def load(self, data):
        lines = data.strip().split('\n')
        if not lines:
            return

        header_parts = lines[0].split()
        self.position = QPoint(int(header_parts[1]), int(header_parts[2]))
        self.group_size = QSize(int(header_parts[3]), int(header_parts[4]))
        self.color = QColor(header_parts[5])
        self.selected = (header_parts[6] == "1")
        child_count = int(header_parts[7])

        self.children = []
        current_line = 1

        for _ in range(child_count):
            if current_line >= len(lines):
                break

            line = lines[current_line]
            obj_type = line.split()[0]
            obj = create_graphic_object(obj_type)
            if obj:
                obj.load(line)
                self.children.append(obj)
            current_line += 1

        self._update_bounds()


def create_graphic_object(obj_type):
    types = {
        "Rectangle": lambda: Rectangle(QPoint(0, 0), QSize(50, 50), QColor("blue")),
        "Square": lambda: Square(QPoint(0, 0), 50, QColor("blue")),
        "Ellipse": lambda: Ellipse(QPoint(0, 0), QSize(50, 50), QColor("blue")),
        "Circle": lambda: Circle(QPoint(0, 0), 25, QColor("blue")),
        "Triangle": lambda: Triangle(QPoint(0, 0), QSize(50, 50), QColor("blue")),
        "Line": lambda: Line(QPoint(0, 0), QPoint(50, 50), QColor("blue")),
        "Group": Group
    }

    creator = types.get(obj_type)
    return creator() if creator else None


class ShapeContainer:
    def __init__(self):
        self.objects = []

    def clear(self):
        for obj in self.objects:
            if obj.is_group():
                # Рекурсивно очищаем детей групп
                for child in obj.get_children():
                    if hasattr(child, 'is_group') and child.is_group():
                        self._clear_group(child)
        self.objects.clear()

    def _clear_group(self, group):
        for child in group.get_children():
            if hasattr(child, 'is_group') and child.is_group():
                self._clear_group(child)

    def add_object(self, obj):
        self.objects.append(obj)

    def remove_object(self, obj):
        if obj in self.objects:
            self.objects.remove(obj)

    def get_objects(self):
        return self.objects

    def group_selected_objects(self, selected):
        # ФИЛЬТРУЕМ только объекты из контейнера и не группы
        valid_objects = [obj for obj in selected if obj in self.objects and not obj.is_group()]

        if len(valid_objects) < 2:
            return None

        group = Group()

        # УДАЛЯЕМ объекты из контейнера и добавляем в группу
        for obj in valid_objects:
            self.remove_object(obj)
            group.add(obj)
            obj.selected = False

        # ДОБАВЛЯЕМ группу обратно в контейнер
        self.add_object(group)
        group.selected = True
        return group

    def ungroup(self, group):
        if not group or not group.is_group():
            return

        group_objects = group.get_children()
        self.remove_object(group)

        # ВОЗВРАЩАЕМ объекты в контейнер
        for obj in group_objects:
            self.add_object(obj)
            obj.selected = True

    def save_to_file(self, filename):
        try:
            with open(filename, 'w', encoding='utf-8') as file:
                file.write(f"{len(self.objects)}\n")
                for obj in self.objects:
                    obj.save(file)
            return True
        except Exception as e:
            print(f"Save error: {e}")
            return False

    def load_from_file(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                lines = file.readlines()

            if not lines:
                return False

            count = int(lines[0].strip())
            self.clear()

            current_line = 1
            loaded_count = 0

            for _ in range(count):
                if current_line >= len(lines):
                    break

                line = lines[current_line].strip()
                if not line:
                    current_line += 1
                    continue

                obj_type = line.split()[0]
                obj = create_graphic_object(obj_type)

                if obj:
                    if obj_type == "Group":
                        # Для групп читаем дополнительные строки с детьми
                        group_lines = [line]
                        child_count = int(line.split()[7])
                        for i in range(child_count):
                            if current_line + 1 < len(lines):
                                current_line += 1
                                group_lines.append(lines[current_line].strip())
                        obj.load('\n'.join(group_lines))
                    else:
                        obj.load(line)

                    self.add_object(obj)
                    loaded_count += 1

                current_line += 1

            return loaded_count > 0
        except Exception as e:
            print(f"Load error: {e}")
            return False


class Canvas(QWidget):
    def __init__(self):
        super().__init__()
        self.container = ShapeContainer()
        self.current_shape = "Rectangle"
        self.current_color = QColor("blue")
        self.selected_objects = []

        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumSize(800, 600)

    def set_current_shape(self, shape_type):
        self.current_shape = shape_type

    def set_current_color(self, color):
        self.current_color = color

    def get_selected_objects(self):
        return self.selected_objects

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), Qt.white)

        for obj in self.container.get_objects():
            obj.draw(painter)

    def _get_object_at(self, point):
        objects = self.container.get_objects()
        for obj in reversed(objects):
            if obj.contains(point):
                return obj
        return None

    def _update_selection(self, obj, ctrl_pressed):
        if not ctrl_pressed:
            for selected_obj in self.selected_objects:
                selected_obj.selected = False
            self.selected_objects.clear()

        if obj:
            if ctrl_pressed:
                if obj in self.selected_objects:
                    obj.selected = False
                    self.selected_objects.remove(obj)
                else:
                    obj.selected = True
                    self.selected_objects.append(obj)
            else:
                obj.selected = True
                self.selected_objects.append(obj)

    def mousePressEvent(self, event):
        ctrl_pressed = event.modifiers() & Qt.ControlModifier
        clicked_obj = self._get_object_at(event.pos())

        self._update_selection(clicked_obj, ctrl_pressed)

        if not clicked_obj and not ctrl_pressed:
            new_obj = None
            pos = event.pos()

            if self.current_shape == "Rectangle":
                new_obj = Rectangle(pos, QSize(80, 60), self.current_color)
            elif self.current_shape == "Square":
                new_obj = Square(pos, 60, self.current_color)
            elif self.current_shape == "Ellipse":
                new_obj = Ellipse(pos, QSize(80, 60), self.current_color)
            elif self.current_shape == "Circle":
                new_obj = Circle(pos, 40, self.current_color)
            elif self.current_shape == "Triangle":
                new_obj = Triangle(pos, QSize(80, 60), self.current_color)
            elif self.current_shape == "Line":
                new_obj = Line(pos, pos + QPoint(80, 0), self.current_color)

            if new_obj:
                self.container.add_object(new_obj)
                new_obj.selected = True
                self.selected_objects.append(new_obj)

        self.update()

    def keyPressEvent(self, event):
        step = 5
        bounds = QRect(0, 0, self.width(), self.height())

        if event.key() == Qt.Key_Delete:
            for obj in self.selected_objects:
                self.container.remove_object(obj)
            self.selected_objects.clear()
            self.update()
            return

        for obj in self.selected_objects:
            if not obj:
                continue

            if event.key() == Qt.Key_Up:
                obj.move(0, -step, bounds)
            elif event.key() == Qt.Key_Down:
                obj.move(0, step, bounds)
            elif event.key() == Qt.Key_Left:
                obj.move(-step, 0, bounds)
            elif event.key() == Qt.Key_Right:
                obj.move(step, 0, bounds)
            elif event.key() == Qt.Key_Plus:
                obj.resize(step, step, bounds)
            elif event.key() == Qt.Key_Minus:
                obj.resize(-step, -step, bounds)

        self.update()

    def group_selected(self):
        if len(self.selected_objects) < 2:
            QMessageBox.information(self, "Group", "Select at least 2 shapes to group")
            return

        group = self.container.group_selected_objects(self.selected_objects)
        if group:
            self.selected_objects = [group]
            self.update()

    def ungroup_selected(self):
        if len(self.selected_objects) != 1:
            QMessageBox.information(self, "Ungroup", "Select exactly one group to ungroup")
            return

        selected = self.selected_objects[0]
        if selected.is_group():
            self.container.ungroup(selected)
            self.selected_objects.clear()
            self.update()
        else:
            QMessageBox.information(self, "Ungroup", "Selected object is not a group")

    def save_to_file(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Save Project", "", "Vector Files (*.vec)")
        if filename:
            if not filename.endswith(".vec"):
                filename += ".vec"
            if self.container.save_to_file(filename):
                QMessageBox.information(self, "Success", "Project saved successfully!")
            else:
                QMessageBox.warning(self, "Error", "Failed to save project!")

    def load_from_file(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Load Project", "", "Vector Files (*.vec)")
        if filename:
            if self.container.load_from_file(filename):
                self.selected_objects.clear()
                self.update()
                QMessageBox.information(self, "Success", "Project loaded successfully!")
            else:
                QMessageBox.warning(self, "Error", "Failed to load project!")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Vector Editor - Lab 6")

        self.canvas = Canvas()
        self.setCentralWidget(self.canvas)

        self._create_toolbar()

    def _create_toolbar(self):
        toolbar = QToolBar("Tools")
        self.addToolBar(toolbar)

        rect_action = QAction("Rectangle", self)
        square_action = QAction("Square", self)
        ellipse_action = QAction("Ellipse", self)
        circle_action = QAction("Circle", self)
        triangle_action = QAction("Triangle", self)
        line_action = QAction("Line", self)

        group_action = QAction("Group", self)
        ungroup_action = QAction("Ungroup", self)
        save_action = QAction("Save", self)
        load_action = QAction("Load", self)
        color_action = QAction("Color", self)

        toolbar.addAction(rect_action)
        toolbar.addAction(square_action)
        toolbar.addAction(ellipse_action)
        toolbar.addAction(circle_action)
        toolbar.addAction(triangle_action)
        toolbar.addAction(line_action)
        toolbar.addSeparator()
        toolbar.addAction(group_action)
        toolbar.addAction(ungroup_action)
        toolbar.addSeparator()
        toolbar.addAction(save_action)
        toolbar.addAction(load_action)
        toolbar.addSeparator()
        toolbar.addAction(color_action)

        rect_action.triggered.connect(lambda: self.canvas.set_current_shape("Rectangle"))
        square_action.triggered.connect(lambda: self.canvas.set_current_shape("Square"))
        ellipse_action.triggered.connect(lambda: self.canvas.set_current_shape("Ellipse"))
        circle_action.triggered.connect(lambda: self.canvas.set_current_shape("Circle"))
        triangle_action.triggered.connect(lambda: self.canvas.set_current_shape("Triangle"))
        line_action.triggered.connect(lambda: self.canvas.set_current_shape("Line"))

        group_action.triggered.connect(self.canvas.group_selected)
        ungroup_action.triggered.connect(self.canvas.ungroup_selected)
        save_action.triggered.connect(self.canvas.save_to_file)
        load_action.triggered.connect(self.canvas.load_from_file)

        color_action.triggered.connect(self._change_color)

    def _change_color(self):
        color = QColorDialog.getColor(QColor("blue"), self)
        if color.isValid():
            self.canvas.set_current_color(color)
            for obj in self.canvas.get_selected_objects():
                obj.set_color(color)
            self.canvas.update()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Создаем папку для сохранений если её нет
    if not os.path.exists("saved_projects"):
        os.makedirs("saved_projects")

    window = MainWindow()
    window.resize(1000, 700)
    window.show()

    sys.exit(app.exec_())