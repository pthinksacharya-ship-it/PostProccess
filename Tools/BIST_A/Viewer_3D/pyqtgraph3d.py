from PyQt5.QtWidgets import QApplication, QWidget, QGridLayout, QMainWindow, QVBoxLayout, QHBoxLayout, QStackedLayout, QTabWidget
from PyQt5.QtGui import QPalette, QColor, QVector3D
from PyQt5 import QtCore
import pyqtgraph as pg
# from PyQt5.QtCore import QThread, pyqtSignal, pyqtSlot
from pyqtgraph.opengl import GLViewWidget, GLGridItem, GLMeshItem, MeshData, GLLinePlotItem, GLScatterPlotItem

import time
import sys
from stl import mesh
import numpy as np
import regex as re

import OpenGL.GL as gl        # python wrapping of OpenGL
from OpenGL import GLU


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQtGraph3D")

        self.sew_file = open("C:\\Users\\SARKASO\\Desktop\\CheckSew\\X118-596_13102022.sew", "r")
        self.sew_text = self.sew_file.read()

        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.North)
        self.tabs.setMovable(True)

        self.viewer = GLViewWidget()
        self.viewer.setWindowTitle('STL Viewer')
        self.viewer.setCameraPosition(distance=1)

        self.loadWorldModel()

        self.currentSTL = None
        self.showSTL(r'facemodel.stl')

        # fps = 15
        # timer = QtCore.QTimer()
        # timer.timeout.connect(self.updateSTL)
        # timer.setInterval(1000 / fps)
        # timer.start()

        g = GLGridItem()
        g.setSize(10, 10)
        g.setSpacing(0.5, 0.5)
        self.viewer.addItem(g)
        # First Tab
        self.tabs.addTab(self.viewer, 'CarModels')

        self.setCentralWidget(self.tabs)
        self.setMouseTracking(True)

    def showSTL(self, filename):
        if self.currentSTL:
            self.viewer.removeItem(self.currentSTL)

        vertexes, faceColors = self.loadSTL(filename)
        self.meshdata = MeshData(vertexes=vertexes, faceColors=faceColors)
        self.mesh = GLMeshItem(meshdata=self.meshdata, smooth=False, drawFaces=True, shader='shaded', drawEdges=True, edgeColor=(1, 1, 1, 1))
        # mesh.rotate(90, x=0, y=0, z=1)
        # mesh.rotate(-30, x=0, y=1, z=0)

        self.mesh.rotate(-90, x=1, y=0, z=0)
        self.mesh.rotate(0, x=0, y=1, z=0)
        self.mesh.rotate(0, x=0, y=0, z=1)
        # Z-axis movement wrt green (Yaw)
        # Y-axis movement wrt blue  (Roll)
        # X-axis movement wrt red   (Pitch)
        self.mesh.translate(0,0,0)

        # mesh.glRotated(90, 0, 0, 1)
        self.mesh.scale(x=0.75,y=0.75,z=0.75, local=True)
        self.viewer.addItem(self.mesh)


        self.viewer.setCameraPosition(pos=QVector3D(0, 0, 1), distance=5, azimuth=30, elevation=0)
        x_axis = GLLinePlotItem(pos=np.array([[0,0,0], [0.2,0,0]]), color = [1.0,0,0,1],width=2, antialias=False)
        y_axis = GLLinePlotItem(pos=np.array([[0, 0, 0], [0, 0.2, 0]]), color=[0, 0, 1.0, 1], width=2, antialias=False)
        z_axis = GLLinePlotItem(pos=np.array([[0, 0, 0], [0, 0, 0.2]]), color=[0, 1.0, 0, 1], width=2, antialias=False)
        self.viewer.addItem(x_axis)
        self.viewer.addItem(y_axis)
        self.viewer.addItem(z_axis)



        # self.viewer.addItem(GLScatterPlotItem(pos=[[1,2,3], [7,8,9], [4,4,4], [4,5,6]], size=5))
        #print(type(self.viewer.cameraPosition())

        self.currentSTL = self.mesh

    def loadSTL(self, filename):
        m = mesh.Mesh.from_file(filename)
        vertexes = []
        for i in range(m.data.shape[0]):
            vertexes.append(m.data[i][1])

        faceColors = []
        for i in range(m.data.shape[0]):
            faceColors.append(np.append(m.data[i][0],m.data[i][2]))

        #shape = m.points.shape
        #points = m.points.reshape(-1, 3)
        #faces = np.arange(points.shape[0]).reshape(-1, 3)
        return np.array(vertexes), np.array(faceColors)

    def createROIPlane(self,pt_A,pt_B,pt_C,pt_D):

        AB = GLLinePlotItem(pos=np.array([pt_A, pt_B]), color=[1.0, 1.0, 1.0, 1], width=2, antialias=False)
        BD = GLLinePlotItem(pos=np.array([pt_B, pt_D]), color=[1.0, 1.0, 1.0, 1], width=2, antialias=False)
        CA = GLLinePlotItem(pos=np.array([pt_C, pt_A]), color=[1.0, 1.0, 1.0, 1], width=2, antialias=False)
        CD = GLLinePlotItem(pos=np.array([pt_C, pt_D]), color=[1.0, 1.0, 1.0, 1], width=2, antialias=False)
        self.viewer.addItem(AB)
        self.viewer.addItem(BD)
        self.viewer.addItem(CA)
        self.viewer.addItem(CD)

    def loadWorldModel(self):
        """
        * Understand LHD or RHD
        * Parse sew file -> Create World Model
        *
        :return:
        """
        screen_detected = re.findall(r'(\s*Screen\s*:\s*{\s*[a-zA-Z0-9 ,-_"()\n]+})', self.sew_text)
        screens_dict = dict()
        world_model_dict = dict()
        for each_screen in screen_detected:
            # each_screen = screen_detected[1]
            each_screen = re.sub(r'(\s*Screen\s*:\s*{\s*)', '', each_screen)
            each_screen = re.sub(r'}', '', each_screen)
            screen_definitions = each_screen.split("\n")

            for each_screen_definitions in screen_definitions:
                # print(each_screen_definitions)
                name = re.findall(r'(name\s*=\s*\"[a-zA-Z0-9 ,-_"()\n]+\")', each_screen_definitions)
                upperLeft = re.findall(r'(upperLeft\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)
                xAxis = re.findall(r'(xAxis\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)
                yAxis = re.findall(r'(yAxis\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)
                size = re.findall(r'(size\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)
                resolution = re.findall(r'(resolution\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_screen_definitions)

                if len(name) > 0:
                    name_info = re.sub(r'name\s*=\s*', '', name[0]).replace('\"', '').strip()
                if len(upperLeft) > 0:
                    upperLeft_info = list(map(float, re.sub('upperLeft\s*=\s*', '', upperLeft[0]).strip().split(",")))
                if len(xAxis) > 0:
                    xAxis_info = list(map(float, re.sub('xAxis\s*=\s*', '', xAxis[0]).strip().split(",")))
                if len(yAxis) > 0:
                    yAxis_info = list(map(float, re.sub('yAxis\s*=\s*', '', yAxis[0]).strip().split(",")))
                if len(size) > 0:
                    size_info = list(map(float, re.sub('size\s*=\s*', '', size[0]).strip().split(",")))
                if len(resolution) > 0:
                    resolution_info = list(
                        map(float, re.sub('resolution\s*=\s*', '', resolution[0]).strip().split(",")))

            # Because we know all the sew created were in this format.
            # if we use some custom sew then calculation of pt_B and pt_C will vary.
            pt_A = np.array(upperLeft_info)
            pt_B = pt_A + np.array(xAxis_info)
            pt_C = pt_A - np.array(yAxis_info)
            AB = np.linalg.norm(np.array(pt_A) - np.array(pt_B))
            xAxis_hat = np.array(xAxis_info) / np.linalg.norm(np.array(xAxis_info))
            pt_D = list(AB*xAxis_hat + pt_C)
            self.createROIPlane(pt_A,pt_B,pt_C,pt_D)

        points_detected = re.findall(r'(\s*CalibrationPoint3D\s*:\s*{\s*[a-zA-Z0-9 ,-_"()\n]+})', self.sew_text)
        points_list = []
        for each_point in points_detected:
            # each_point = points_detected[0]
            each_point = re.sub(r'(\s*CalibrationPoint3D\s*:\s*{\s*)', '', each_point)
            each_point = re.sub(r'}', '', each_point)
            point_definitions = each_point.split("\n")

            for each_point_definitions in point_definitions:
                # print(each_point_definitions)
                pt_name = re.findall(r'(name\s*=\s*\"[a-zA-Z0-9 ,-_"()\n]+\")', each_point_definitions)
                center = re.findall(r'(center\s*=\s*[a-zA-Z0-9 ,-_"()\n]+)', each_point_definitions)

                if len(pt_name) > 0:
                    pt_name_info = re.sub(r'name\s*=\s*', '', pt_name[0]).replace('\"', '').strip()
                    pt_name_info = 'POI_{0:03}'.format(int(pt_name_info.replace('POI_', '')))
                if len(center) > 0:
                    center_info = list(map(float, re.sub('center\s*=\s*', '', center[0]).strip().split(",")))
                # break

            points_list.append([center_info[0],center_info[1],center_info[2]])
            # points_dict[pt_name_info] = {'x': center_info[0],
            #                              'y': center_info[1],
            #                              'z': center_info[2]
            #                              }
            self.viewer.addItem(GLScatterPlotItem(pos=points_list, size=5, color = [0, 0, 0.1, 1]))
        # pass

    def updateSTL(self):
        # self.mesh = GLMeshItem(meshdata=self.meshdata, smooth=False, drawFaces=True, shader='shaded', drawEdges=True,
        #                        edgeColor=(1, 1, 1, 1))
        # Head Orientation
        self.mesh.rotate(0, x=1, y=0, z=0) # Pitch
        self.mesh.rotate(30, x=0, y=1, z=0) # Yaw
        self.mesh.rotate(0, x=0, y=0, z=1) # Roll
        # Head Position
        self.mesh.translate(0, 10, 0)
        self.viewer.addItem(self.mesh)
        print('updated')


class Color(QWidget):

    def __init__(self, color):
        super(Color, self).__init__()
        self.setAutoFillBackground(True)

        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(color))
        self.setPalette(palette)

app = QApplication(sys.argv)
window = MainWindow()
window.showMaximized()

fps = 5
timer = QtCore.QTimer()
timer.timeout.connect(window.updateSTL)
timer.setInterval(1000 / fps)
timer.start()

app.exec()