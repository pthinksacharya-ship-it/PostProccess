import ast
import json
import os
import pandas as pd
import time

from Tools.MetaScan.Scripts.src.data.db_loader import ConfigLoader
from Tools.MetaScan.Scripts.src.data.jsonPathProvider import JsonPathProvider
from Tools.MetaScan.Scripts.src.processing.common_check_processor import CommonCheckProcessor
from Tools.MetaScan.Scripts.src.processing.cpd import CPD
from Tools.MetaScan.Scripts.src.processing.fid import FID
from Tools.MetaScan.Scripts.src.processing.sod import SOD
from Tools.MetaScan.Scripts.src.processing.payloadPrep import PreparePayload
from Tools.MetaScan.Scripts.src.processing.pre_proccess_payload import PreProccessPayload
from Tools.MetaScan.Scripts.src.processing.utilities import Utilities
from Tools.MetaScan.Scripts.src.data.Json_loader import JsonLoader
from Tools.MetaScan.Scripts.src.processing.LookUpChecks import LookUpChecks
from Instanciter.Instanceaes import Objects
from Tools.MetaScan.Scripts.src.processing.foladerValidater import FolderValidator
from Tools.MetaScan.Scripts.src.data.payload_sqlite3_reader import Sqlite3Reader
import warnings
warnings.filterwarnings('ignore')

logger = Objects.logger

json_path_provider = JsonPathProvider(logger)


def prepare_preproccessing_payload(preProccessing_sqlite_connection):
    try:
        logger.info("pre_proccessing_payload in main started")
        pre_process_payload_instance = PreProccessPayload(logger,preProccessing_sqlite_connection)
        preprocess_payload_dict = pre_process_payload_instance.preprocess_collector()
        if preprocess_payload_dict:
            logger.info("pre_proccessing_payload  in main sucessfully")
            return preprocess_payload_dict
        else:
            logger.info("pre_proccessing_payload  in main sucessfully")
            return {}
    except Exception as e:
        logger.error(f"pre_proccessing_payload  in main error: {e}")



def lookup_checks(metadata_staging_table_df, sqlite3_file_path, preProcessing_sqlite3_connection):
    results_of_functions = {}
    try:
        lookup_checks = LookUpChecks(sqlite3_file_path, logger, preProcessing_sqlite3_connection)
        results_of_functions["check_acqui_Lookup_users"] = lookup_checks.check_acqui_Lookup_users(metadata_staging_table_df)


        return results_of_functions
    except Exception as e:
        logger.error(f"Excepthion in lookup_checks: {e}")

def get_payload(sqlite_file_path = None, date = None):
    try:
        # sqlite_file_path = str(sqlite_file_path)
        common_check_validator = CommonCheckProcessor(logger=logger, sqlite_file_path=sqlite_file_path, date=date)
        if common_check_validator.basic_dataframe is None:
            return None
        payLoad_to_ui_instance = PreparePayload()
        subjectIDs_jsonfile_path = json_path_provider.get_subjectids_jsonfile_path('subjectIDdata.json')
        payLoad_to_ui = payLoad_to_ui_instance.prepare_payload(common_check_validator.basic_dataframe, subjectIDs_jsonfile_path , logger)
        return (common_check_validator, payLoad_to_ui[0], payLoad_to_ui[1])
    except Exception as e:
        logger.error(f"Error in get_payload {e}")

def load_ini_config():
    config_path = ConfigLoader.get_config_path('config.ini')
    if not os.path.exists(config_path):
        logger.error('Config File Not Found')
        raise FileNotFoundError(f"Config file not found: {config_path}")

    config = ConfigLoader.config_object.read(config_path)
    return config


def folder_validater(inputFolder):
    try:
        logger.info(f"folder_validater started for input folder: {inputFolder}")
        json_provider = JsonPathProvider(logger)
        relativePath = json_provider.get_relativePath('FileValidaterPayload.sqlite3')
        sqlite_reader = Sqlite3Reader()
        main_df = sqlite_reader.readSqlite3Payload(relativePath,logger)
        folder_validater_instance = FolderValidator(inputFolder, main_df[0], logger)
        folder_validater_instance.folder_sanitey_check()
        folder_validater_instance.files_folder_recording_level_is_present_check()
        folder_validater_instance.files_folder_sub_recording_level_is_present_check()
        folder_validater_instance.sqlit3_file_size_check()


        result_df = folder_validater_instance.return_df()

        logger.info("folder_validater ended successfully")
        return result_df
    except Exception as e:
        logger.error(f"Error in folder_validater error: {e}")


def main(sqlite_file_path, date):
    try:
        '''Initialize configuration'''
        # Along with log level and time
        logger.info("The metadata validate started")
        # config_loader_instance = ConfigLoader('config/config.ini')

        logger.info(ConfigLoader)
        json_loader = JsonLoader(logger)
        config_loader_instance = ConfigLoader()
        config_loader_instance_filepath = config_loader_instance.get_config_path('config.ini')

        #load Protocals
        json_loader_instance_filepath = json_path_provider.get_protocal_json_path(['SeatingArrgiment.json','protocals.json'])

        config_loader_instance.config_object.read(config_loader_instance_filepath)
        # logger.info(f"The configuration file path is {confg}")
        '''Read config.ini file variables from FILEPATHS section'''
        logger.info("Reading Filepath from config.ini")
        # Only Required Columns in df
        required_columns = ast.literal_eval(config_loader_instance.config_object.get("REQUIREDCOLUMNS", "required_columns"))
        input_json_file_path = ast.literal_eval(config_loader_instance.config_object.get("FILEPATHS", "InputJsonFilePath"))
        sod_cpd_json_file_path = ast.literal_eval(config_loader_instance.config_object.get("FILEPATHS", "SodCpdKpiJsonFilePath"))
        logger.info("Reading Filepath from config.ini done")

        # print(config_loader_instance.config_object.sections())
        '''Read input.json file data'''
        logger.info("Reading input json file")
        # logger.info(os.listdir(r'../../../MetaScanConfig'))
        with open(input_json_file_path) as json_file:
            json_input_data = json.load(json_file)
        logger.info("Reading input json FILE DONE")

        """read sod_cpd_kpi json input"""
        logger.info("Reading sod_cpd_json json file")
        with open(sod_cpd_json_file_path) as sod_cpd:
            sod_cpd_kpi_json_data = json.load(sod_cpd)
        logger.info("Reading sod_cpd_json json file done")


        protocals = json_loader.loadMultiJsonFiles(json_loader_instance_filepath)




        '''Read COMMONCHECKS section from config.ini file'''
        config_info = config_loader_instance.config_object['COMMONCHECKS']
        null_values_list = ast.literal_eval(config_loader_instance.config_object.get("COMMONCHECKS", "NullValuesToCheck"))
        unique_values_list = ast.literal_eval(config_loader_instance.config_object.get("COMMONCHECKS", "UniqueValuesToCheck"))
        '''Read ERROR_MESSAGES section from config.ini file'''
        error_messages_config_info = config_loader_instance.config_object['ERROR_MESSAGES']

        # WP1_EG_Checks
        null_value_columns_eg = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "NullValueColumnsEG"))
        unique_value_columns_eg = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "UniqueValueColumnsEG"))
        na_value_column_eg = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "NAValueColumnsEG"))

        # WP1_EMT_Checks
        null_value_columns_emt = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "NullValueColumnsEMT"))
        unique_value_columns_emt = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "UniqueValueColumnsEMT"))
        na_value_column_emt = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "NAValueColumnsEMT"))

        # WP1_HO_HP_Checks
        null_value_columns_ho_hp = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "NullValueColumnsHOHP"))
        unique_value_columns_ho_hp = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "UniqueValueColumnsHOHP"))
        na_value_column_ho_hp = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1", "NAValueColumnsHOHP"))

        # WP2_SOD_Checks
        null_value_columns_sod = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2", "NullValueColumnsSOD"))
        unique_value_columns_sod = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2", "UniqueValueColumnsSOD"))
        na_value_column_sod = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2", "NAValueColumnsSOD"))

        # WP3_FID_Checks
        null_value_columns_fid = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE3", "NullValueColumnsFID"))
        unique_value_columns_fid = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE3", "UniqueValueColumnsFID"))
        na_value_column_fid = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE3", "NAValueColumnsFID"))

        # WP4_CPD_Checks
        null_value_columns_cpd = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4", "NullValueColumnsCPD"))
        unique_value_columns_cpd = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4", "UniqueValueColumnsCPD"))
        na_value_column_cpd = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4", "NAValueColumnsCPD"))

        '''Read KPI sections from config.ini file'''
        #KPI Common Checks
        null_value_columns_kpi = ast.literal_eval(config_loader_instance.config_object.get("COMMONCHECKS_KPI", "NullValueColumns_KPI"))
        unique_value_columns_kpi = ast.literal_eval(config_loader_instance.config_object.get("COMMONCHECKS_KPI", "UniqueValueColumns_KPI"))
        na_value_column_kpi = ast.literal_eval(config_loader_instance.config_object.get("COMMONCHECKS_KPI", "NAValueColumns_KPI"))

        #KPI_DMS Checks
        null_value_columns_kpidms= ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1_KPI", "NullValueColumns_KPIDMS"))
        unique_value_columns_kpidms= ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1_KPI", "UniqueValueColumns_KPIDMS"))
        na_value_column_kpidms = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1_KPI", "NAValueColumns_KPIDMS"))
        DmsKpiRequirementNumbers = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1_KPI", "Requirement_Numbers"))
        DmsKpicollectionCampaing = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1_KPI", "Collection_campaing"))
        number_of_requirement_numbers = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1_KPI", "Number_of_requirement_number"))
        column_names = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE1_KPI", "Column_Names"))


        #KPI_SOD Checks
        sod_wp2_kpi = config_loader_instance.config_object['WORKPACKAGE2_KPI']
        null_value_columns_kpisod = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "NullValueColumns_KPISOD"))
        unique_value_columns_kpisod = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "UniqueValueColumns_KPISOD"))
        child_adult_values_list_KPISOD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "ChildAdultToCheck_KPI"))
        custom_values_list_KPISOD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "CustomStringToCheck_KPI"))
        object_child_column_list_KPISOD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "ObjectChildColumnToCheck_KPI"))
        object_child_value_list_KPISOD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "ObjectChildValueToCheck_KPI"))
        static_req_list_KPISOD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "StaticList_KPI"))
        drive_req_list_KPISOD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "DriveList_KPI"))
        crs_null_column_list_KPISOD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "ChildNullColumnList_KPI"))
        Seat_Occupancy_Cols = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "Seat_Occupancy_Cols"))
        Constant_Check_Seat_Values = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "Constant_Check_Seat_Values"))
        empty_carrecording_ID_Requirement_Number = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE2_KPI", "Empty_carrecording_ID_Requirement_Number"))

        #KPI_FID Checks
        null_value_columns_kpifid = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE3_KPI", "NullValueColumns_KPIFID"))
        unique_value_columns_kpifid = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE3_KPI", "UniqueValueColumns_KPIFID"))
        na_value_column_kpifid = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE3_KPI", "NAValueColumns_KPIFID"))

        #KPI_CPD Checks
        null_value_columns_kpicpd= ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4_KPI", "NullValueColumns_KPICPD"))
        unique_value_columns_kpicpd= ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4_KPI", "UniqueValueColumns_KPICPD"))
        child_null_column_list_KPICPD_KPICPD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4_KPI", "ChildNullColumnList_KPICPD"))
        seatOccupancy_values_list_KPICPD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4_KPI", "seatOccupancy"))
        seat_occupancy_list = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4_KPI", "seatOccupancyColumns"))
        columns_peaking_list_KPICPD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4_KPI", "columnsPeakingList_KPICPD"))
        requirementNumber_columns_peaking_list_KPICPD = ast.literal_eval(config_loader_instance.config_object.get("WORKPACKAGE4_KPI", "RequirementNumbercolumnsPeakingList_KPICPD"))


        '''Prepare basic dataframe based on input from Common Check Processor'''

        common_check_validator = CommonCheckProcessor(logger = logger, sqlite_file_path= sqlite_file_path, date= date)
        #
        # if common_check_validator.basic_dataframe is None:
        #     return None
        #
        # payLoad_to_ui_instance = PreparePayload()
        # payLoad_to_ui = payLoad_to_ui_instance.prepare_payload(common_check_validator.basic_dataframe, logger)

        '''Initialize utilities class'''
        utilities_validator = Utilities(logger)

        t_v_kpi_split_list = common_check_validator.basic_dataframe['isInTrainSet'].unique().tolist()
        train_validate_value = [1,2]
        kpi_value = [4]
        t_v_data_list = []
        kpi_data_list = []
        all_results = []
        if len(t_v_kpi_split_list) > 0:
            print(t_v_kpi_split_list)
            for t_v_kpi_value in t_v_kpi_split_list:
                kpi_flag = False
                t_v_flag = False
                if t_v_kpi_value in train_validate_value:
                    t_v_data_list.append(t_v_kpi_value)
                    t_v_flag = True
                elif t_v_kpi_value in kpi_value:
                    kpi_data_list.append(t_v_kpi_value)
                    kpi_flag = True
                else:
                    logger.info('Isintrainset is wrong {t_v_kpi_value}')

                common_checks = []
                CommonChecksStartTime = time.time()
                t_v_df = common_check_validator.basic_dataframe[common_check_validator.basic_dataframe['isInTrainSet'] == t_v_kpi_value]
                if t_v_flag:
                    '''Process common checks'''
                    #print("Dataframe: ", common_check_validator.head(5))
                    logger.info("common check validater started for train and validate")
                    common_checks = [
                        utilities_validator.validate_null_values(
                            t_v_df , null_values_list ,
                            error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                            ) ,
                        utilities_validator.unique_value_check(
                            t_v_df , unique_values_list ,
                            error_messages_config_info [ 'UniqueValueErrorMessage' ]
                            ) ,
                        common_check_validator.durationofframes_value_check(
                            error_messages_config_info [ 'DurationOfFramesErrorMessage' ]
                            ) ,
                        utilities_validator.duplicate_requirement_number(t_v_df, error_messages_config_info [ 'EgAlgoduplicateRequirementNumberErrorMessage' ]),
                        common_check_validator.carrecording_id_check(error_messages_config_info)
                        ]

                    logger.info("common check validater ended for train and validate")
                if kpi_flag:
                    '''Process kpi common checks'''
                    logger.info("common check validater started for KPI")
                    common_checks = [
                        utilities_validator.validate_null_values(
                            t_v_df , null_value_columns_kpi ,
                            error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                            ) ,
                        utilities_validator.unique_value_check(
                            t_v_df , unique_value_columns_kpi ,
                            error_messages_config_info [ 'UniqueValueErrorMessage' ]
                            ) ,
                        utilities_validator.validate_NA_value_check(
                            t_v_df , json_input_data , na_value_column_kpi ,
                            error_messages_config_info [ 'NaValueErrorMessage' ]
                            ) ,
                        utilities_validator.validate_Lighting_Conditions(
                            t_v_df ,
                            error_messages_config_info [ 'LightingConditionErrorMessage' ]
                            ) ,
                        utilities_validator.validate_Recording_Scenario(
                            t_v_df ,
                            error_messages_config_info [ 'RecordingScenarioErrorMessage' ]
                            ),
                        utilities_validator.requirement_number_checks_DMS_KPI(
                            t_v_df,
                            DmsKpiRequirementNumbers,
                            error_messages_config_info['DmsKpiMissingRequirementNumberErrorMessage'],
                            error_messages_config_info['DmsNumberOfRequirementNumberErrorMessage'],
                            number_of_requirement_numbers
                        ),
                        utilities_validator.requirement_number_colletion_type_error_check_Dms_kpi(
                            t_v_df,
                            error_messages_config_info['DmsKpiColletionTypeRequirrementNumberErrorMessage'],
                            column_names,
                            json_input_data['DmsKpiColletionType'],
                            DmsKpicollectionCampaing
                        ),
                        common_check_validator.carrecording_id_check(error_messages_config_info)
                        ]
                    logger.info("common check validater ended for KPI")
                # CommonChecksEndTime = time.time()
                # print(f"Total time taken to run common checks for the isintrainset {t_v_kpi_value} : {CommonChecksEndTime-CommonChecksStartTime} mins")
                 
                '''Add common check results'''
                if common_checks:
                    all_results.append(pd.concat(common_checks))

                collection_type_list = t_v_df['Colletion_type'].unique().tolist()
                logger.info(f'_____Train/Validate/KPI Value : {t_v_kpi_value} and Collection Type List : {collection_type_list}_____')
                error_collection_type_list = []
                for collection_type_value in collection_type_list:
                    WPChecksStartTime = time.time()
                    t_v_kpi_collection_type_df = t_v_df[t_v_df['Colletion_type'] == collection_type_value]
                    
                    '''Process specific checks'''
                    try:
                        checks = []
                        if  (collection_type_value == json_input_data['CollectionTypeMapping']['WP1']['DMSEyeGazeTracking']) | (collection_type_value == json_input_data['CollectionTypeMapping']['WP1']['DMSEyeGazeTrackingLab']):
                            if t_v_flag:
                                checks = [
                                    utilities_validator.validate_diver_check(
                                        t_v_kpi_collection_type_df ,
                                        error_messages_config_info [ 'DriverValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df , null_value_columns_eg ,
                                        error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                        ) ,
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df , unique_value_columns_eg ,
                                        error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_NA_value_check(
                                        t_v_kpi_collection_type_df , json_input_data , na_value_column_eg ,
                                        error_messages_config_info [ 'NaValueErrorMessage' ]
                                        ) ,
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        )
                                    # utilities_validator.protocal_Based_Validater(
                                    #     t_v_kpi_collection_type_df , error_messages_config_info, protocals[1],subjectIDs_payload,
                                    # )
                                        ]

                            elif kpi_flag:
                                checks = [
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df , null_value_columns_kpidms ,
                                        error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                        ) ,
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df , unique_value_columns_kpidms ,
                                        error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_NA_value_check(
                                        t_v_kpi_collection_type_df , json_input_data , na_value_column_kpidms ,
                                        error_messages_config_info [ 'NaValueErrorMessage' ]
                                        ),
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        )
                                    ]
                        elif collection_type_value == json_input_data['CollectionTypeMapping']['WP1']['DMSEyelidMouth']:
                            if t_v_flag:
                                checks = [
                                    utilities_validator.validate_diver_check(
                                        t_v_kpi_collection_type_df ,
                                        error_messages_config_info [ 'DriverValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df , null_value_columns_emt ,
                                        error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                        ) ,
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df , unique_value_columns_emt ,
                                        error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_NA_value_check(
                                        t_v_kpi_collection_type_df , json_input_data , na_value_column_emt ,
                                        error_messages_config_info [ 'NaValueErrorMessage' ]
                                        ),
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        )
                                    ]
                            elif kpi_flag:
                               checks = [
                                   utilities_validator.validate_null_values(
                                       t_v_kpi_collection_type_df , null_value_columns_kpidms ,
                                       error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                       ) ,
                                   utilities_validator.unique_value_check(
                                       t_v_kpi_collection_type_df , unique_value_columns_kpidms ,
                                       error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                       ) ,
                                   utilities_validator.validate_NA_value_check(
                                       t_v_kpi_collection_type_df , json_input_data , na_value_column_kpidms ,
                                       error_messages_config_info [ 'NaValueErrorMessage' ]
                                       ),
                                   common_check_validator.validate_beard_based_gender(
                                       error_messages_config_info [ 'BeardValueErrorMessage' ]
                                       )
                                   ]
                        elif (collection_type_value == json_input_data['CollectionTypeMapping']['WP1']['DMSHeadOrientation']) | (collection_type_value == json_input_data['CollectionTypeMapping']['WP1']['DMSHeadPositioning']):
                            if t_v_flag:
                                checks = [
                                    utilities_validator.validate_diver_check(
                                        t_v_kpi_collection_type_df ,
                                        error_messages_config_info [ 'DriverValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df , null_value_columns_ho_hp ,
                                        error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                        ) ,
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df , unique_value_columns_ho_hp ,
                                        error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_NA_value_check(
                                        t_v_kpi_collection_type_df , json_input_data , na_value_column_ho_hp ,
                                        error_messages_config_info [ 'NaValueErrorMessage' ]
                                        ) ,
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        )
                                    ]
                            elif kpi_flag:
                                 checks = [
                                     utilities_validator.validate_null_values(
                                         t_v_kpi_collection_type_df , null_value_columns_kpidms ,
                                         error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                         ) ,
                                     utilities_validator.unique_value_check(
                                         t_v_kpi_collection_type_df , unique_value_columns_kpidms ,
                                         error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                         ) ,
                                     utilities_validator.validate_NA_value_check(
                                         t_v_kpi_collection_type_df , json_input_data , na_value_column_kpidms ,
                                         error_messages_config_info [ 'NaValueErrorMessage' ]
                                         ) ,
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        )
                                     ]
                        elif collection_type_value == json_input_data['CollectionTypeMapping']['WP2']['SeatOccupancyDetection']:
                            if t_v_flag:
                                checks = [
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df , null_value_columns_sod ,
                                        error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                        ) ,
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df , unique_value_columns_sod ,
                                        error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_NA_value_check(
                                        t_v_kpi_collection_type_df , json_input_data , na_value_column_sod ,
                                        error_messages_config_info [ 'NaValueErrorMessage' ]
                                        ) ,
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        )
                                    ]
                            elif kpi_flag:
                                sod_validator = SOD(logger, sqlite_file_path)
                                cpd_validator = CPD(logger, sqlite_file_path)
                                checks = [
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df , null_value_columns_kpisod ,
                                        error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                        ) ,
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df , unique_value_columns_kpisod ,
                                        error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                        ) ,
                                    sod_validator.validate_objects_check(
                                        t_v_kpi_collection_type_df ,
                                        error_messages_config_info [ 'ObjectIdDependentTaggingErrorMessage' ]
                                        ) ,
                                    sod_validator.validate_childseat_check(
                                        t_v_kpi_collection_type_df ,
                                        error_messages_config_info [ 'ChildSeatIdDependentTaggingErrorMessage' ]
                                        ) ,
                                    cpd_validator.sod_cpd_participantid_kpi(
                                        t_v_kpi_collection_type_df , columns_to_check = seatOccupancy_values_list_KPICPD
                                        ) ,
                                    cpd_validator.child_adult_value_check_kpi(
                                        t_v_kpi_collection_type_df ,
                                        seat_occupancy_columns = seatOccupancy_values_list_KPICPD ,
                                        columns_to_check = child_adult_values_list_KPISOD ,
                                        values_to_check = custom_values_list_KPISOD ,
                                        errormessage = sod_wp2_kpi [ 'AgeHeightErrorMessage_KPI' ]
                                        ) ,
                                    cpd_validator.object_c_seat_kpi(
                                        t_v_kpi_collection_type_df ,
                                        seat_occupancy_columns = seatOccupancy_values_list_KPICPD ,
                                        columns_to_check = object_child_column_list_KPISOD ,
                                        values_to_check = object_child_value_list_KPISOD
                                        ) ,
                                    cpd_validator.sod_drive_static_check_kpi(
                                        t_v_kpi_collection_type_df , static_list = static_req_list_KPISOD ,
                                        drive_list = drive_req_list_KPISOD
                                        ) ,
                                    cpd_validator.object_null_check_kpi(
                                        t_v_kpi_collection_type_df ,
                                        columns_to_check = seatOccupancy_values_list_KPICPD ,
                                        dic_obj = sod_cpd_kpi_json_data [ 'Objects' ]
                                        ) ,



                                    # cpd_validator.crs_column_check_kpi(
                                    #     t_v_kpi_collection_type_df ,
                                    #     columns_to_check = seatOccupancy_values_list_KPICPD ,
                                    #     dic_obj = sod_cpd_kpi_json_data [ 'ChildSeats' ] ,
                                    #     null_column_to_check = crs_null_column_list_KPISOD
                                    #     ) ,
                                    # cpd_validator.peeking_column_check_kpi(
                                    #     t_v_kpi_collection_type_df ,
                                    #     columns_to_check = seatOccupancy_values_list_KPICPD ,
                                    #     dic_obj = sod_cpd_kpi_json_data [ 'ChildSeats' ] ,
                                    #     null_column_to_check = crs_null_column_list_KPISOD
                                    #     ) ,


                                    cpd_validator.kpi_sod_cpd_seat_occupany_value_check(
                                        t_v_kpi_collection_type_df , Seat_Occupancy_Cols , Constant_Check_Seat_Values ,
                                        error_messages_config_info [ 'DriverValueErrorMessage' ]
                                        ) ,
                                    cpd_validator.find_carrecordings_with_multiple_occupancy_values_same_seat(
                                        t_v_kpi_collection_type_df , Seat_Occupancy_Cols ,
                                        error_messages_config_info [ 'MultipleOccupancySameSeatErrorMessage' ]
                                        ) ,
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        )
                                    ]

                        elif collection_type_value == json_input_data['CollectionTypeMapping']['WP4']['ChildPresenceDetection']:
                            if t_v_flag:
                                checks = [
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df ,
                                        null_value_columns_cpd ,
                                        error_messages_config_info [
                                            'NullValueErrorMessage' ] , isnull = True
                                        ) ,
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df ,
                                        unique_value_columns_cpd ,
                                        error_messages_config_info [
                                            'UniqueValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_NA_value_check(
                                        t_v_kpi_collection_type_df , json_input_data ,
                                        na_value_column_cpd ,
                                        error_messages_config_info [
                                            'NaValueErrorMessage' ]
                                        ) ,
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        )
                                    ]
                            elif kpi_flag:
                                sod_validator = SOD(logger, sqlite_file_path)
                                cpd_validator = CPD(logger, sqlite_file_path)
                                checks = [
                                    cpd_validator.cpd_kpi_child_in_seat_checks(
                                        t_v_kpi_collection_type_df,
                                        sod_cpd_kpi_json_data [ 'SeatWithChildInChildSeat' ],
                                        error_messages_config_info [ 'DriverValueErrorMessage' ], False,
                                        columns_to_check = seatOccupancy_values_list_KPICPD
                                        ),
                                    cpd_validator.cpd_kpi_child_in_seat_checks(
                                        t_v_kpi_collection_type_df, sod_cpd_kpi_json_data [
                                            'SeatWithAdultChildOccupantHoldingObjectsOrChildSeats' ],
                                        error_messages_config_info [ 'DriverValueErrorMessage' ], False,
                                        columns_to_check = seatOccupancy_values_list_KPICPD
                                        ),
                                    cpd_validator.cpd_kpi_child_in_seat_checks(
                                        t_v_kpi_collection_type_df, sod_cpd_kpi_json_data [
                                            'SeatingScenariosAdultChild' ], error_messages_config_info [
                                            'DriverValueErrorMessage' ], True,
                                        columns_to_check = seatOccupancy_values_list_KPICPD
                                        ),
                                    cpd_validator.cpd_kpi_child_in_seat_checks(
                                        t_v_kpi_collection_type_df,
                                        sod_cpd_kpi_json_data [ 'ChildAgeMappingForCpdKpi' ],
                                        error_messages_config_info [ 'DriverValueErrorMessage' ], False,
                                        columns_to_check = seatOccupancy_values_list_KPICPD
                                        ),
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df, null_value_columns_kpicpd,
                                        error_messages_config_info [
                                            'NullValueErrorMessage' ], isnull = True
                                        ),
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df , unique_value_columns_kpicpd ,
                                        error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                        ) ,
                                    sod_validator.validate_objects_check(
                                        t_v_kpi_collection_type_df, error_messages_config_info [
                                            'ObjectIdDependentTaggingErrorMessage' ], 0
                                        ),
                                    sod_validator.validate_childseat_check(
                                        t_v_kpi_collection_type_df, error_messages_config_info [
                                            'ChildSeatIdDependentTaggingErrorMessage' ], 0
                                        ),
                                    cpd_validator.cpd_kpi_age_check(
                                        t_v_kpi_collection_type_df,
                                        sod_cpd_kpi_json_data [ 'ChildAgeMappingForCpdKpi' ],
                                        error_messages_config_info [ 'AgeErrorMessage' ]
                                        ),
                                    cpd_validator.cpd_kpi_duplicate_seat_occupancy(
                                        t_v_kpi_collection_type_df, seat_occupancy_list
                                        ),
                                    cpd_validator.kpi_sod_cpd_seat_occupany_value_check(
                                        t_v_kpi_collection_type_df, Seat_Occupancy_Cols, Constant_Check_Seat_Values,
                                        error_messages_config_info [ 'DriverValueErrorMessage' ]
                                        ),
                                    cpd_validator.find_carrecordings_with_multiple_occupancy_values_same_seat(
                                        t_v_kpi_collection_type_df, Seat_Occupancy_Cols,
                                        error_messages_config_info [ 'MultipleOccupancySameSeatErrorMessage' ]
                                        ) ,
                                    common_check_validator.validate_beard_based_gender(
                                        error_messages_config_info [ 'BeardValueErrorMessage' ]
                                        ),
                                    cpd_validator.childseat_booster_seat_kpi(
                                        t_v_kpi_collection_type_df ,
                                        seatOccupancy_values_list_KPICPD ,
                                        child_null_column_list_KPICPD_KPICPD,
                                        sod_cpd_kpi_json_data['combined_dict']
                                        ) ,
                                    cpd_validator.peeking_kpi(
                                        t_v_kpi_collection_type_df ,
                                        columns_to_check = columns_peaking_list_KPICPD ,
                                        requiremetNumber = requirementNumber_columns_peaking_list_KPICPD
                                        ) ,
                                    sod_validator.participantid_zero(t_v_kpi_collection_type_df,
                                                                    error_messages_config_info[ 'EmptyCarrecardingIDErrorMessage' ]
                                                                    ,empty_carrecording_ID_Requirement_Number)
                                    ]
                        elif collection_type_value == json_input_data['CollectionTypeMapping']['WP3']['FaceIdentification']:
                           if t_v_flag:
                               checks = [
                                   utilities_validator.validate_null_values(
                                       t_v_kpi_collection_type_df ,
                                       null_value_columns_fid ,
                                       error_messages_config_info [
                                           'NullValueErrorMessage' ] , isnull = True
                                       ) ,
                                   utilities_validator.unique_value_check(
                                       t_v_kpi_collection_type_df ,
                                       unique_value_columns_fid ,
                                       error_messages_config_info [
                                           'UniqueValueErrorMessage' ]
                                       ) ,
                                   utilities_validator.validate_NA_value_check(
                                       t_v_kpi_collection_type_df , json_input_data ,
                                       na_value_column_fid ,
                                       error_messages_config_info [
                                           'NaValueErrorMessage' ]
                                       )
                                   ]
                           elif kpi_flag:
                                fid_validator = FID(logger, sqlite_file_path)
                                checks = [
                                    utilities_validator.validate_null_values(
                                        t_v_kpi_collection_type_df , null_value_columns_kpifid ,
                                        error_messages_config_info [ 'NullValueErrorMessage' ] , isnull = True
                                        ) ,
                                    utilities_validator.unique_value_check(
                                        t_v_kpi_collection_type_df , unique_value_columns_kpifid ,
                                        error_messages_config_info [ 'UniqueValueErrorMessage' ]
                                        ) ,
                                    utilities_validator.validate_NA_value_check(
                                        t_v_kpi_collection_type_df , json_input_data , na_value_column_kpifid ,
                                        error_messages_config_info [ 'NaValueErrorMessage' ]
                                        ) ,
                                    fid_validator.accessories_check_kpifid(
                                        t_v_kpi_collection_type_df ,
                                        error_messages_config_info [ 'AccessoriesOpticalIdErrorMessage' ]
                                        )
                                    ]
                        elif collection_type_value == json_input_data['CollectionTypeMapping']['WP3']['FaceSpoofing']:
                            pass
                        else:
                            logger.info(f"CollectionType : {collection_type_value} doesn't exists, Provide valid CollectionType Value!!!")
                        # 
                        '''Add specific checks results'''
                        if checks:
                            all_results.append(pd.concat(checks))
                        # 
                        WPChecksEndTime = time.time()
                        print(f"Total time taken to run WP checks: {WPChecksEndTime-WPChecksStartTime} seconds")
                    except Exception as e:
                        error_collection_type_list.append(collection_type_value)
                        logger.info(f"Error processing collection type {collection_type_value}: {e}")


        '''Combine the data'''
        result_df = pd.concat(all_results) if all_results else pd.DataFrame()
        copy_result_df = result_df[required_columns].copy()
        result_df = result_df.reset_index(drop=True)
        '''Print Value For Testing'''
        logger.info(result_df.shape)

        return result_df, copy_result_df, True

    except Exception as e:
            logger.error(f"Exception in MAIN Function:{str(e)}")
            return None, copy_result_df, False



# if __name__ == '__main__':
#     df = main(r"C:\Users\ACHARPR\Desktop\05-11-2025\Sqlite_WP1_VAIHI_20250805.sqlite3",r"C:\Users\ACHARPR\Desktop\05-11-2025",None,"2025-05-08")
#     logger.info(df)
#     df.to_csv("adwawsgergh.csv", index=False)
