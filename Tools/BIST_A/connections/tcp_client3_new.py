import struct
import traceback

# from configs import camera_info, connects
import regex as re
import numpy as np

import Tools.BIST_A.connections.smarteye93_bufferread.socket_client as sc_smarteye93_bufferread
from Tools.BIST_A.connections.NatNetSDK.Samples.PythonClient.NatNetClient_new import NatNetClient
from Tools.BIST_A.connections import gt_data

ENUM_GET_CALIBRATION_PARAMS = 50


# BIST Data Streams
class get_synced_data(sc_smarteye93_bufferread.SocketClient, NatNetClient):
    def __init__(self, type='tcp', IMG_HEADER_SIZE=101, GT_HEADER_SIZE=4, DEPTH_HEADER_SIZE=41, PACKET_HEADER_SIZE=50, NUMBER_OF_PACKETS=5):
        self.msg = ''
        self.new_msg = True
        self.msg_length = None
        self.type = type
        self.IMG_HEADER_SIZE = IMG_HEADER_SIZE
        self.DEPTH_HEADER_SIZE = DEPTH_HEADER_SIZE
        self.GT_HEADER_SIZE = GT_HEADER_SIZE
        self.PACKET_HEADER_SIZE = PACKET_HEADER_SIZE
        self.NUMBER_OF_PACKETS = NUMBER_OF_PACKETS
        # self.dq_gt_readtime = collections.deque()
        super(get_synced_data, self).__init__()
        self.init(self.type)
        self.sme_json_formatter_obj = gt_data.GT_Log()

    def get_packet_header(self):
        unpacked_header_info = struct.unpack(
            "{0}s{0}s{0}s{0}s{0}s".format(str(int(self.PACKET_HEADER_SIZE / self.NUMBER_OF_PACKETS))),
            self.received_bytes[0:self.PACKET_HEADER_SIZE])

        try:
            # print(unpacked_header_info)
            out = {
                'aptiv_packet_size': int(re.match(r'[0-9]+', unpacked_header_info[0].decode('ISO-8859-1')).group()),
                'gt_packet_size': int(re.match(r'[0-9]+', unpacked_header_info[1].decode('ISO-8859-1')).group()),
                'depth_packet_size_realsense': int(
                    re.match(r'[0-9]+', unpacked_header_info[2].decode('ISO-8859-1')).group()),
                'depth_packet_size_kinect': int(
                    re.match(r'[0-9]+', unpacked_header_info[3].decode('ISO-8859-1')).group()),
                'opti_track_packet_size': int(
                    re.match(r'[0-9]+', unpacked_header_info[4].decode('ISO-8859-1')).group())
            }
            #print("Out:", out)
            return out
        except Exception as err:
            print('Error in unpacking header info.')
            print(traceback.format_exc())

    # def get_calibration_params(self):

    def get_img_header(self):

        headerVersion, \
        FrameType, \
        SequenceNumber, \
        Payload_size, \
        timestamp, \
        timeSinceLastFrame, \
        frameNumber, \
        imageWidth, \
        imageHeight, \
        illuminationStatus, \
        frameType, \
        errorCode, \
        cameraExtrinsic01, \
        cameraExtrinsic02, \
        cameraExtrinsic03, \
        cameraExtrinsic04, \
        cameraExtrinsic05, \
        cameraExtrinsic06, \
        cameraExtrinsic07, \
        cameraExtrinsic08, \
        cameraExtrinsic09, \
        cameraExtrinsic10, \
        cameraExtrinsic11, \
        cameraExtrinsic12, \
        cameraVoltage, \
        cameraTemperature, \
        payloadSize \
            = struct.unpack('<HIIIQIIIIBBBffffffffffffffI',
                            self.received_bytes[self.PACKET_HEADER_SIZE:self.PACKET_HEADER_SIZE + self.IMG_HEADER_SIZE])

        return {
            'headerVersion': headerVersion,
            'FrameType': FrameType,
            'SequenceNumber': SequenceNumber,
            'Payload_size': Payload_size,
            'timestamp': timestamp,
            'timeSinceLastFrame': timeSinceLastFrame,
            'frameNumber': frameNumber,
            'imageWidth': imageWidth,
            'imageHeight': imageHeight,
            'illuminationStatus': illuminationStatus,
            'frameType': frameType,
            'errorCode': errorCode,
            'cameraExtrinsic01': cameraExtrinsic01,
            'cameraExtrinsic02': cameraExtrinsic02,
            'cameraExtrinsic03': cameraExtrinsic03,
            'cameraExtrinsic04': cameraExtrinsic04,
            'cameraExtrinsic05': cameraExtrinsic05,
            'cameraExtrinsic06': cameraExtrinsic06,
            'cameraExtrinsic07': cameraExtrinsic07,
            'cameraExtrinsic08': cameraExtrinsic08,
            'cameraExtrinsic09': cameraExtrinsic09,
            'cameraExtrinsic10': cameraExtrinsic10,
            'cameraExtrinsic11': cameraExtrinsic11,
            'cameraExtrinsic12': cameraExtrinsic12,
            'cameraVoltage': cameraVoltage,
            'cameraTemperature': cameraTemperature,
            'payloadSize': payloadSize
        }

    def get_img_payload(self, payload_size):
        return self.received_bytes[
               self.PACKET_HEADER_SIZE + self.IMG_HEADER_SIZE:self.PACKET_HEADER_SIZE + self.IMG_HEADER_SIZE + payload_size]

    def get_depth_header(self):
        received_bytes = self.__receive_data(self.DEPTH_HEADER_SIZE)
        # print(len(received_bytes))
        unpacked_header_info = struct.unpack('<21s20s', received_bytes)

        out = {
            'frameNumber': int(re.match(r'[0-9]+', unpacked_header_info[0].decode('ISO-8859-1')).group()),
            'timestamp': int(re.match(r'[0-9]+', unpacked_header_info[1].decode('ISO-8859-1')).group())
        }

        return out

    def get_depth_payload(self, payload_size):
        return self.__receive_data(payload_size)       

    def get_gt(self):
        # print('GT data value before: {} and after: {}'.format(
        #     self.PACKET_HEADER_SIZE+IMG_HEADER_SIZE+IMAGE_PAYLOAD_SIZE,
        #     self.PACKET_HEADER_SIZE + self.subpacket_size['aptiv_packet_size']))
        # print('Hello!!')
        self.set_buffer(self.received_bytes[self.PACKET_HEADER_SIZE + self.subpacket_size['aptiv_packet_size']:
                                            self.PACKET_HEADER_SIZE + self.subpacket_size['aptiv_packet_size'] +
                                            self.subpacket_size['gt_packet_size']])
        '''Add parameter self.received_bytes[self.PACKET_HEADER_SIZE+IMG_HEADER_SIZE+IMAGE_PAYLOAD_SIZE+ [gt_packet_size]'''
        return self.receive()
    
    def get_kinect_data(self):
        kinect = self.received_bytes[self.PACKET_HEADER_SIZE + self.subpacket_size['aptiv_packet_size'] +
                                             self.subpacket_size['gt_packet_size'] + self.subpacket_size[
                                                 'depth_packet_size_realsense']:
                                             self.PACKET_HEADER_SIZE + self.subpacket_size['aptiv_packet_size'] +
                                             self.subpacket_size['gt_packet_size'] + self.subpacket_size[
                                                 'depth_packet_size_realsense'] +
                                             self.subpacket_size['depth_packet_size_kinect']]
        header = dict({'Kinect_frameNumber': kinect[:21].decode("ISO-8859-1").strip('\x00').split('\x00')[0], 'Kinect_timestamp':kinect[21:41].decode("ISO-8859-1").rstrip('\x00').split('\x00')[0]})
        image_payload = kinect[41:]
        return header, image_payload 

    def get_opti_data(self):
        self.opti_data = self.received_bytes[self.PACKET_HEADER_SIZE + self.subpacket_size['aptiv_packet_size'] +
                                             self.subpacket_size['gt_packet_size'] + self.subpacket_size['depth_packet_size_realsense'] +
                                             self.subpacket_size['depth_packet_size_kinect']:
                                             self.PACKET_HEADER_SIZE + self.subpacket_size['aptiv_packet_size'] +
                                             self.subpacket_size['gt_packet_size'] + self.subpacket_size['depth_packet_size_realsense'] +
                                             self.subpacket_size['depth_packet_size_kinect'] + self.subpacket_size[
                                                 'opti_track_packet_size']]

        # print(type(self.opti_data))
        streaming_client = NatNetClient()
        streaming_client.new_frame_listener = self.receive_new_frame
        streaming_client.rigid_body_listener = self.receive_rigid_body_frame
        return streaming_client.run(self.opti_data)

    def receive_new_frame(self, data_dict):
        order_list = ["frameNumber", "markerSetCount", "unlabeledMarkersCount", "rigidBodyCount", "skeletonCount",
                      "labeledMarkerCount", "timecode", "timecodeSub", "timestamp", "isRecording",
                      "trackedModelsChanged"]
        dump_args = False
        if dump_args == True:
            out_string = "    "
            for key in data_dict:
                out_string += key + "="
                if key in data_dict:
                    out_string += data_dict[key] + " "
                out_string += "/"
            # print(out_string)

    # This is a callback function that gets connected to the NatNet client. It is called once per rigid body per frame
    def receive_rigid_body_frame(self, new_id, position, rotation):
        # print("Received frame for rigid body", new_id, " ", position, " ", rotation)
        return {'id': new_id, 'position': position, 'rotation': rotation}

    def read(self, raw_data):
        img_header = {'None' : None}
        img_payload = np.zeros((2592, 1944), dtype=np.uint16)
        sme_data = {'None' : None}
        depth_header = {'None' : None}
        depth_payload = {'None' : None}
        kinect_payload = np.zeros((512, 512), dtype=np.uint16)
        kinect_header = {'None' : None}
        opti_track_data = {'None' : None}

        self.received_bytes = raw_data

        self.subpacket_size = self.get_packet_header()
        # print(self.subpacket_size)
        try:
            if self.subpacket_size['aptiv_packet_size'] > 0:
                img_header = self.get_img_header()
                img_payload = self.get_img_payload(img_header['payloadSize'])

            if self.subpacket_size['gt_packet_size'] > 0:

                # if self.subpacket_size['aptiv_packet_size'] == 0:
                #     IMG_HEADER_SIZE = 0
                #     IMAGE_PAYLOAD_SIZE = 0
                # else:
                #     IMG_HEADER_SIZE = self.IMG_HEADER_SIZE
                #     IMAGE_PAYLOAD_SIZE = img_header['payloadSize']
                # tic = time.time_ns()
                self.sme_json_formatter_obj.reset_row_dict()
                sme_data = self.sme_json_formatter_obj.find_key_value(DICT=self.get_gt())
                # self.dq_gt_readtime.append(time.time_ns() - tic)





            if self.subpacket_size['depth_packet_size_realsense'] > 0:
                # print(self.subpacket_size['depth_packet_size'])
                depth_header = self.get_depth_header()
                # print(depth_header)
                depth_payload = self.get_depth_payload(self.subpacket_size['depth_packet_size'] - self.DEPTH_HEADER_SIZE)
                # print(len(depth_payload))
                # print('********************************', gt_data)

            if self.subpacket_size['depth_packet_size_kinect'] > 0:
                kinect_header, kinect_payload = self.get_kinect_data()
                #print('___________Getting Kinect Data_________', kinect_header)



            if self.subpacket_size['opti_track_packet_size'] > 0:
                #opti_track_data = self.get_opti_data()
                self.sme_json_formatter_obj.reset_row_dict()
                opti_track_data = self.sme_json_formatter_obj.find_key_value(DICT=self.get_opti_data(), key_name='sOptiTrack')

        except:
            print('Error in reading data.')
            print(traceback.format_exc())

        # print(type(gt_data), type(img_payload))
        return {
            'image_header': img_header,
            'image_payload': img_payload,
            'sme_data': sme_data,
            'depth_header_realsense': depth_header,
            'depth_payload_realsense': depth_payload,
            'depth_header_kinect': kinect_header,
            'depth_payload_kinect': kinect_payload,
            'opti_track_data': opti_track_data,
        }
