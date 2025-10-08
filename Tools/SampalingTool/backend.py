import os
import xml.etree.ElementTree as ET
import shutil
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
from Utillites.getFilePaths import PathProvider
from Instanciter.Instanceaes import Objects
from tqdm import tqdm
import psutil
import time
import json
from logging.handlers import RotatingFileHandler
import ctypes
import traceback
import sys
import configparser  # For parsing INI files

# Setup logging
# Check if running as an executable
# if getattr(sys, 'frozen', False):
#     log_directory = os.path.dirname(sys.executable)
# else:  # Running as a script
#     log_directory = os.path.dirname(os.path.abspath(__file__))
# log_file_path = os.path.join(log_directory, "process_logs.log")
#
# # Rotating File Handler
# log_handler = RotatingFileHandler(log_file_path, maxBytes=5 * 1024 * 1024, backupCount=3)
# log_handler.setLevel(logging.INFO)
# log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
# log_handler.setFormatter(log_formatter)
#
# # Console Handler
# console_handler = logging.StreamHandler()
# console_handler.setFormatter(log_formatter)
# console_handler.setLevel(logging.INFO)
#
# # Apply handlers to root logger
# logging.getLogger().setLevel(logging.INFO)
# logging.getLogger().addHandler(log_handler)
# logging.getLogger().addHandler(console_handler)

logging = Objects.logger



config = configparser.ConfigParser()
config_file_path =  PathProvider.getRandomFilePath('SampalingConfig', "config.ini")
if os.path.exists(config_file_path):
    config.read(config_file_path)
    eg_bin_size_threshold_mb = config.getint('SIZES', 'eg_bin_size', fallback=8)
    ho_hp_bin_size_threshold_mb = config.getint('SIZES', 'ho_hp_bin_size', fallback=10)
    ho_hp_bin_sampled = config.getint('SIZES', 'ho_hp_bin_sampled', fallback=3)
    logging.info(
        f"Loaded configuration: EG Bin Size Threshold = {eg_bin_size_threshold_mb} MB, HO/HP Bin Size Threshold = {ho_hp_bin_size_threshold_mb} MB, Number of HO/HP bin files filtered is = {ho_hp_bin_sampled}")
else:
    eg_bin_size_threshold_mb = 8
    ho_hp_bin_size_threshold_mb = 10
    ho_hp_bin_sampled = "1/3"
    logging.warning(
        f"Configuration file not found at {config_file_path}. Using default bin size thresholds: EG = {eg_bin_size_threshold_mb} MB, HO/HP = {ho_hp_bin_size_threshold_mb} MB, Number of HO/HP bin files filtered is = {ho_hp_bin_sampled}")

def get_car_recording_id_from_path(folder_path):
    """
    Extracts the car recording ID from the folder path.
    """
    return os.path.basename(os.path.normpath(folder_path))


def find_tagging_info_xml(folder_path, xml_file_name):
    """
    Looks for 'Tagging_Info.xml' inside the 'Files' subdirectory of the provided path.
    Returns full path if found, otherwise None.
    """
    tagging_info_path = os.path.join(folder_path, "Files", xml_file_name)

    if os.path.exists(tagging_info_path):
        if os.path.getsize(tagging_info_path) > 0:
            # logging.info(f"Found non-empty Tagging_Info.xml at: {tagging_info_path}")
            return tagging_info_path
        else:
            logging.error(f"Tagging_Info.xml is empty in: {folder_path}")
            raise ValueError(f"Tagging_Info.xml is empty in: {folder_path}")
    else:
        logging.error(f"Tagging_Info.xml not found in: {folder_path}")
    return None



def get_acqui_data(input_path):
    """Parses the Acqui metadata JSON file to get the collection type and isInTrainSet flag."""
    full_path = os.path.join(input_path, "Files", "Acqui_Metadata.json")
    try:
        with open(full_path, "r") as file:
            acqui_data = json.load(file)
            collection_type = acqui_data['recording_tab']['Colletion_type']
            is_in_train_set = acqui_data['participant_tab'][0]['isInTrainSet']
            is_in_train_set_flag = 1 if is_in_train_set == 'Evaluation' else 0
            return collection_type, is_in_train_set_flag
    except FileNotFoundError:
        logging.error(f"Acqui_Metadata.json not found at: {full_path}")
        return None, None
    except (json.JSONDecodeError, KeyError, IndexError) as e:
        logging.error(f"Error reading Acqui_Metadata.json at {full_path}: {e}")
        return None, None


def get_tagged_bin_ranges(xml_path):
    """
    Parses 'Tagging_Info.xml' and returns a dictionary mapping bin numbers to POI names.
    """
    tagged_ranges = {}
    try:
        if os.path.getsize(xml_path) == 0:
            logging.warning(f"XML file is empty: {xml_path}")
            return tagged_ranges
        tree = ET.parse(xml_path)
        root = tree.getroot()
        for config in root.findall('Configuration'):
            try:
                start_bin_elem = config.find("./ConfigElement[@Name='Starting_MPIC_Bin_Number']")
                end_bin_elem = config.find("./ConfigElement[@Name='Ending_MPIC_Bin_Number']")
                poi_name_elem = config.find("./ConfigElement[@Name='POI_Name']")
                if start_bin_elem is None or end_bin_elem is None or poi_name_elem is None:
                    raise ValueError(f"Tagging_Info.xml is empty in {xml_path}")
                start_bin = int(start_bin_elem.get('Value'))
                end_bin = int(end_bin_elem.get('Value'))
                poi_name = poi_name_elem.get('Value')

                for bin_num in range(start_bin, end_bin + 1):
                    tagged_ranges[bin_num] = poi_name
            except (AttributeError, ValueError) as e:
                logging.warning(f"Tagging_Info.xml is empty in {xml_path}")
                raise ValueError(f"Tagging_Info.xml is empty in {xml_path}")
    except ET.ParseError as e:
        logging.error(f"Error parsing XML at {xml_path}: {e}", exc_info=True)
    return tagged_ranges


def copy_file(args):
    """Copies a binary file from source to destination."""
    src_path, dest_path = args
    try:
        shutil.copyfile(src_path, dest_path)
        return True
    except Exception as e:
        logging.error(f"Error copying {os.path.basename(src_path)} from {src_path} to {dest_path}: {e}")
        return False


def get_available_storage(path):
    """Check how much free space (in GB) is available at the given path."""
    try:
        if not os.path.exists(path):
            logging.error(f"Path does not exist: {path}")
            return None

        # For Windows
        if sys.platform == "win32":
            available = ctypes.c_ulonglong(0)
            ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                ctypes.c_wchar_p(os.path.abspath(path)),
                ctypes.byref(available),
                None,
                None,
            )
            free_gb = available.value / (1024 ** 3)
        else:
            # For Linux/macOS
            stats = os.statvfs(path)
            free_gb = (stats.f_bavail * stats.f_frsize) / (1024 ** 3)

        return free_gb

    except Exception as e:
        logging.error(f"Error getting available storage for {path}: {traceback.format_exc()}")
        return None


def copy_files_with_progress(basePath,files_to_copy, dest_path, car_recording_id, description, max_workers):
    """
    Copies files using a thread pool and displays a progress bar.

    Args:
        files_to_copy (list): List of (src_path, dest_path) tuples.
        dest_path (str): Destination directory.
        car_recording_id (str): Car recording ID for progress bar description.
        description (str): Description for the progress bar (e.g., "Copying EG").
        max_workers (int): Maximum number of worker threads.

    Returns:
        list: List of copied file names.
    """
    # Validate that we have files to copy
    if not files_to_copy:
        logging.error(f"copy_files_with_progress called with empty files list for {car_recording_id}. This indicates a logic error.")
        raise ValueError(f"No files to copy for {car_recording_id}")
    
    logging.info(f"Copying {len(files_to_copy)} files to: {dest_path}", )
    start_time = time.time()
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(copy_file, args) for args in files_to_copy]
        for _ in tqdm(
                as_completed(futures),
                total=len(files_to_copy),
                desc=f"{description} {car_recording_id}",
        ):
            pass
    logging.info(f"Copied all files in {time.time() - start_time:.2f} seconds")
    return [os.path.basename(f[0]) for f in files_to_copy]


def sampled_frame_ho_hp(src_dir, car_recording_id, output_root, max_workers_per_recording, size_threshold_mb):
    """
    Samples and copies Hand-Over/Head-Position binary files larger than a threshold.
    """
    # parent_input_directory = os.path.dirname(src_dir)
    parent_input_directory = os.path.dirname(src_dir).split('\\')[-1]
    binary_folder = os.path.join(src_dir, "Binary")
    if not os.path.exists(os.path.join(output_root,parent_input_directory, car_recording_id, "Binary")):
        os.makedirs(os.path.join(output_root,parent_input_directory, car_recording_id, "Binary"))
    dest_path = os.path.join(output_root,parent_input_directory, car_recording_id, "Binary")
    size_threshold_bytes = size_threshold_mb * 1024 * 1024
    files_to_copy = []
    all_bin_files_data = []
    ho_hp_bin_sampled_value = config.getint('SIZES', 'ho_hp_bin_sampled', fallback=3)
    large_bin_files = [
        f
        for f in os.listdir(binary_folder)
        if f.endswith(".bin")
           and os.path.isfile(os.path.join(binary_folder, f))
           and os.path.getsize(os.path.join(binary_folder, f)) > size_threshold_bytes
    ]
    for filename in os.listdir(binary_folder):
        if filename.endswith(".bin"):
            file_path = os.path.join(binary_folder, filename)
            is_large = os.path.getsize(file_path) > size_threshold_bytes
            if ho_hp_bin_sampled_value is not None or ho_hp_bin_sampled_value == 0:
                is_sampled = filename in large_bin_files[2::ho_hp_bin_sampled_value]
            else:
                logging.error(
                    f"For CarRecordindID: {car_recording_id}, given input for filtering number of bin files is incorrect")

            all_bin_files_data.append({
                'bin_file_name': filename,
                'IS_Sampled': True if is_sampled else False,
                'IS_OT_Frame': True if is_large else False
            })

    # Select every 3rd file
    sampled_large_bin_files = large_bin_files[2::ho_hp_bin_sampled_value]
    # Prepare copy arguments
    for filename in sampled_large_bin_files:
        src_path = os.path.join(binary_folder, filename)
        dest_path_file = os.path.join(dest_path, filename)
        files_to_copy.append((src_path, dest_path_file))

    # Check if any files were found to copy
    if len(files_to_copy) == 0:
        logging.error(f"No bin files found to copy for recording {car_recording_id}. This may indicate insufficient files or incorrect filtering.")
        return False, all_bin_files_data

    num_files_to_copy = len(files_to_copy)
    # Check available storage before copying
    required_space_gb = num_files_to_copy * size_threshold_mb / 1024 if num_files_to_copy > 0 else 0
    available_space_gb = get_available_storage(output_root)

    if not isinstance(available_space_gb, (int, float)):
        logging.error(f"Unable to determine available storage for output path: {available_space_gb}")
        return False, all_bin_files_data

    if available_space_gb is None or available_space_gb < required_space_gb:
        error_msg = f"Insufficient storage for recording ID {car_recording_id}. Available: {available_space_gb:.2f} GB, Required: {required_space_gb:.2f} GB"
        logging.error(error_msg)
        raise RuntimeError(error_msg)

    # Only create folder after all validations pass
    try:
        os.makedirs(dest_path, exist_ok=True)
        # copied_files = copy_files_with_progress(files_to_copy, dest_path, car_recording_id, "Copying HO/HP",
        #                                         max_workers_per_recording)
        return True, all_bin_files_data
    except Exception as e:
        # Clean up created folder if processing fails
        try:
            if os.path.exists(dest_path):
                # shutil.rmtree(dest_path)
                logging.info(f"Cleaned up failed recording folder: {dest_path}")
        except Exception as cleanup_error:
            logging.warning(f"Failed to clean up folder {dest_path}: {cleanup_error}")
        raise e


def eg_sampled_bins(input_folder, output_root, car_recording_id, tagged_bins, max_workers_per_recording,
                    size_threshold_mb):
    """
    Copies tagged binary files from the input folder to the output folder.
    Returns list of files copied.
    """
    base_path= os.path.basename(os.path.dirname(input_folder))
    # output_files_path = os.path.join(output_root, "Sampled_Data")
    binary_folder = os.path.join(input_folder, "Binary")

    dest_path = os.path.join(output_root,car_recording_id,"Binary")
    size_threshold_bytes = size_threshold_mb * 1024 * 1024
    files_to_copy = []
    all_bin_files_data = []

    for item in os.listdir(binary_folder):
        if item.endswith(".bin"):
            bin_number_str = os.path.splitext(item)[0]
            try:
                bin_number = int(bin_number_str)
                poi_name = tagged_bins.get(bin_number)
                is_sampled = False
                if poi_name and os.path.getsize(os.path.join(binary_folder, item)) > size_threshold_bytes:
                    src_path = os.path.join(binary_folder, item)
                    dest_path_file = os.path.join(dest_path, item)
                    # logging.info(f"Copying the folder from {src_path} to {dest_path_file}")
                    files_to_copy.append((src_path, dest_path_file))
                    is_sampled = True
                all_bin_files_data.append({
                    'bin_file_name': item,
                    'IS_Sampled': is_sampled,
                    'IS_OT_Frame': True if os.path.getsize(os.path.join(binary_folder, item)) > 10 * 1024 * 1024 else False
                })
            except ValueError:
                logging.warning(f"Invalid bin file name (not a number): {item}")
                all_bin_files_data.append({'bin_file_name': item, 'poi_name': None})
    
    # Check if any files were found to copy
    if len(files_to_copy) == 0:
        logging.error(f"No tagged bin files found to copy for recording {car_recording_id}. This may indicate empty or invalid Tagging_Info.xml. Stopping processing for this recording.")
        return False, all_bin_files_data
    
    num_files_to_copy = len(files_to_copy)
    # Check available storage before copying
    required_space_gb = num_files_to_copy * size_threshold_mb / 1024 if num_files_to_copy > 0 else 0
    available_space_gb = get_available_storage(output_root)

    if not isinstance(available_space_gb, (int, float)):
        logging.error(f"Unable to determine available storage for output path: {available_space_gb}")
        return False, all_bin_files_data

    if available_space_gb is None or available_space_gb < required_space_gb:
        error_msg = f"Insufficient storage for recording ID {car_recording_id}. Available: {available_space_gb:.2f} GB, Required: {required_space_gb:.2f} GB"
        logging.error(error_msg)
        raise RuntimeError(error_msg)

    # Only create folder after all validations pass
    try:
        if not os.path.exists(dest_path):
            os.makedirs(dest_path, exist_ok=True)
            copied_files = copy_files_with_progress(base_path,files_to_copy, output_root, car_recording_id, "Copying EG",
                                                    max_workers_per_recording)
            return True, all_bin_files_data
        else:
            copied_files = copy_files_with_progress(base_path, files_to_copy, output_root, car_recording_id,
                                                    "Copying EG",
                                                    max_workers_per_recording)
            return True, all_bin_files_data
    except Exception as e:
        # Clean up created folder if processing fails
        try:
            if os.path.exists(dest_path):
                # shutil.rmtree(dest_path)
                logging.info(f"Cleaned up failed recording folder: {dest_path}")
        except Exception as cleanup_error:
            logging.warning(f"Failed to clean up folder {dest_path}: {cleanup_error}")
        raise e


def create_sampling_info_json(output_files_path, car_recording_id, collection_type, sampling_ratio="1/3"):
    """
    Creates a JSON file with sampling details and saves it in the Files folder.

    Args:
        output_files_path (str): Path to the Files folder
        car_recording_id (str): ID of the car recording
        collection_type (str): Type of collection (e.g., "MPIC_DMS_HO", "MPIC_DMS_Eye_Tracking_Gaze", etc.)
        sampling_ratio (str): Ratio of bins that are sampled (default: "1/3")

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        sampling_info = {
            "sampling_tool": "1.0.2",
            "recording_id": car_recording_id,
            "collection_type": collection_type,
            "sampling_details": f"{sampling_ratio} Bins are sampled out"
        }

        json_path = os.path.join(output_files_path, f"sampling_info.json")
        with open(json_path, 'w') as f:
            json.dump(sampling_info, f, indent=4)

        logging.info(f"Created sampling info JSON at: {json_path}")
        return True
    except Exception as e:
        logging.error(f"Error creating sampling info JSON: {e}", exc_info=True)
        return False


import os
import shutil

def copy_files_folder(input_folder, output_root, car_recording_id, collection_type, all_bin_files_data=None):
    files_folder = os.path.join(input_folder, "Files")
    output_files_path = os.path.join(output_root, car_recording_id, "Files")
    logging.info(f"Copying FILE {files_folder} to {output_files_path}")
    if not os.path.exists(os.path.join(output_files_path)):
        os.makedirs(output_files_path, exist_ok=True)
        logging.info(f"Creating Files for  {output_files_path}")

    try:
        for item in os.listdir(files_folder):
            src = os.path.join(files_folder, item)
            dst = os.path.join(output_files_path, item)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                try:
                    shutil.copy2(src, dst)
                except PermissionError as e:
                    logging.warning(f"Skipped {src} (file in use): {e}")
        logging.info(f"Copied Files folder to: {output_files_path}")
    except Exception as e:
        logging.error(f"Failed to copy Files folder: {e}", exc_info=True)
        return False

    # Save CSV of all bin files if data is provided
    if all_bin_files_data:
        try:
            df = pd.DataFrame(all_bin_files_data)
            csv_path = os.path.join(output_files_path, f"{car_recording_id}_bin_files.csv")
            df.to_csv(csv_path, index=False)
            logging.info(f"Saved bin file info to CSV: {csv_path}")
        except Exception as e:
            logging.error(f"Error writing CSV: {e}", exc_info=True)
            return False

    # Create sampling info JSON
    sampling_ratio = "1/3" if "MPIC_DMS_HO" in collection_type or "MPIC_DMS_HEAD_POSITION" in collection_type else "POI bins only"
    create_sampling_info_json(output_files_path, car_recording_id, collection_type, sampling_ratio)

    return True


def process_car_recording_folder(input_folder, output_root, max_workers_per_recording):
    """
    Processes one car recording folder based on its collection type.
    """
    output = output_root

    eg_threshold = config.getint('SIZES', 'eg_bin_size', fallback=8)
    ho_hp_threshold = config.getint('SIZES', 'ho_hp_bin_size', fallback=10)
    car_recording_id = get_car_recording_id_from_path(input_folder)
    binary_folder = os.path.join(input_folder, "Binary")
    files_folder = os.path.join(input_folder, "Files")
    # xml_path = find_tagging_info_xml(input_folder)

    folder_name = os.path.basename(input_folder)

    acqui_collection_type, is_intrain = get_acqui_data(input_folder)
    logging.info(f"Processing car recording folder: {car_recording_id}")

    if acqui_collection_type is None:
        logging.error(f"Acqui_Metadata.json is missing or invalid for {car_recording_id}. Skipping.")
        return False
    if is_intrain is None:
        logging.error(f"Could not determine if recording {car_recording_id} is in train set. Skipping.")
        return False

    logging.info(f"Collection Type: {acqui_collection_type}")
    logging.info(f"IsInTrainSet: {is_intrain}")

    xml_path = None
    if acqui_collection_type == "DMS_EyeGazeLab":
        try:
            xml_path = find_tagging_info_xml(input_folder , "Tagging_Info_EGLab.xml")
        except ValueError as e:
            logging.error(f"XML file validation failed for {car_recording_id}: {e}")
            return False

    elif acqui_collection_type =="MPIC_DMS_Eye_Tracking_Gaze":
        try:
            xml_path = find_tagging_info_xml(input_folder, "Tagging_Info.xml")
        except ValueError as e:
            logging.error(f"XML file validation failed for {car_recording_id}: {e}")
            return False

    if is_intrain == 1:
        logging.info(f"Skipping this recording {car_recording_id} as it is KPI Data.")
        return False

    if not os.path.exists(binary_folder):
        logging.error(f"'Binary' folder not found: {binary_folder}")
        return False

    if not os.path.exists(files_folder):
        logging.error(f"'Files' folder not found: {files_folder}")
        return False

    logging.info(f"Processing recording: {car_recording_id}")

    # Determine processing based on collection type
    try:
        if acqui_collection_type == "MPIC_DMS_Eye_Tracking_Gaze" :
            tagged_bins = get_tagged_bin_ranges(xml_path) if xml_path else {}
            success, all_bin_files_data = eg_sampled_bins(
                input_folder, output, car_recording_id, tagged_bins, max_workers_per_recording, eg_threshold
            )
            
            if not success:
                logging.info(f"Skipping recording {car_recording_id} due to processing failure (no files to copy or other error).")
                return False

            files_success = copy_files_folder(input_folder, output, car_recording_id, acqui_collection_type, all_bin_files_data)
            if not files_success:
                # Clean up binary folder if files folder copy failed
                parent_input_directory = os.path.dirname(input_folder).split('/')[-1]
                binary_dest_path = os.path.join(output,  car_recording_id, "Binary")
                copy_files_folder(input_folder, output, car_recording_id, acqui_collection_type, all_bin_files_data)
                try:
                    if os.path.exists(binary_dest_path):
                        # shutil.rmtree(binary_dest_path)
                        logging.info(f"Cleaned up binary folder after files folder copy failure: {binary_dest_path}")
                except Exception as cleanup_error:
                    logging.warning(f"Failed to clean up binary folder {binary_dest_path}: {cleanup_error}")
                return False
            return True


        # elif acqui_collection_type == "MPIC_DMS_HO" or acqui_collection_type == "MPIC_DMS_HEAD_POSITION":
        #     success, all_bin_files_data = sampled_frame_ho_hp(input_folder, car_recording_id, output_root,
        #                                                       max_workers_per_recording, ho_hp_threshold)
        #
        #     if not success:
        #         logging.info(f"Skipping recording {car_recording_id} due to processing failure (no files to copy or other error).")
        #         return False
        #
        #     files_success = copy_files_folder(input_folder, output, car_recording_id, acqui_collection_type, all_bin_files_data)
        #     if not files_success:
        #         # Clean up binary folder if files folder copy failed
        #         parent_input_directory = input_folder.split('/')[-1]
        #         binary_dest_path = os.path.join(input_folder, "Sampled_Data", parent_input_directory, car_recording_id, "Binary")
        #         try:
        #             if os.path.exists(binary_dest_path):
        #                 # shutil.rmtree(binary_dest_path)
        #                 logging.info(f"Cleaned up binary folder after files folder copy failure: {binary_dest_path}")
        #         except Exception as cleanup_error:
        #             logging.warning(f"Failed to clean up binary folder {binary_dest_path}: {cleanup_error}")
        #         return False
        #     return True

        else :
            logging.error(f"Unsupported collection type: {acqui_collection_type} for recording {car_recording_id}")
            return True
    except Exception as e:
        # Clean up any created folders if processing fails
        parent_input_directory = input_folder.split('/')[-1]
        recording_dest_path = os.path.join(output_root, "Sampled_Data", parent_input_directory, car_recording_id)
        try:
            if os.path.exists(recording_dest_path):
                # shutil.rmtree(recording_dest_path)
                logging.info(f"Cleaned up failed recording folder: {recording_dest_path}")
        except Exception as cleanup_error:
            logging.warning(f"Failed to clean up recording folder {recording_dest_path}: {cleanup_error}")
        logging.error(f"Error processing recording {car_recording_id}: {e}", exc_info=True)
        return False
