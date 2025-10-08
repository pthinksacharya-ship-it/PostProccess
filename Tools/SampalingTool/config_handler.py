import configparser
from pathlib import Path
import os
from Utillites.getFilePaths import PathProvider


CONFIG_PATH = PathProvider.getRandomFilePath('SampalingConfig','config.ini')


def load_config():
    """
    Loads the configuration from 'config.ini'. If not found, creates a new one with default values.

    Returns:
        configparser.ConfigParser: The loaded configuration.
    """
    config = configparser.ConfigParser()
    if os.path.exists(CONFIG_PATH):
        config.read(CONFIG_PATH)
    else:
        config["settings"] = {
            "input_path": "",
            "output_path": "",
            "no_of_threads": "4",
        }

        config["SIZES"] = {
            "eg_bin_size": "8",
            "ho_hp_bin_size": "10",
            "ho_hp_bin_sampled": "3"
        }

        with open(CONFIG_PATH, "w") as f:
            config.write(f)

    # Ensure all sections exist
    if not config.has_section("SIZES"):
        config["SIZES"] = {
            "eg_bin_size": "8",
            "ho_hp_bin_size": "10",
            "ho_hp_bin_sampled": "3"
        }

    return config


def save_config(input_path, output_path, no_of_threads, eg_bin_size="8", ho_hp_bin_size="10", ho_hp_bin_sampled= "3"):
    """
    Saves the provided configuration to 'config.ini'.

    Parameters:
        input_path (str): Input directory path.
        output_path (str): Output directory path.
        no_of_threads (str): Number of threads to use.
        eg_bin_size (str): Size for EG bin
        ho_hp_bin_size (str): Size for HO/HP bin
    """
    config = configparser.ConfigParser()

    # Try to read existing config to preserve other sections that might exist
    if CONFIG_PATH.exists():
        config.read(CONFIG_PATH)

    # Update settings section
    if not config.has_section("settings"):
        config.add_section("settings")

    config["settings"]["input_path"] = input_path
    config["settings"]["output_path"] = output_path
    config["settings"]["no_of_threads"] = no_of_threads

    # Update SIZES section
    if not config.has_section("SIZES"):
        config.add_section("SIZES")

    config["SIZES"]["eg_bin_size"] = eg_bin_size
    config["SIZES"]["ho_hp_bin_size"] = ho_hp_bin_size
    config["SIZES"]["ho_hp_bin_sampled"] = ho_hp_bin_sampled
    config["SIZES"]["ho_hp_bin_sampled"] = ho_hp_bin_sampled

    with open(CONFIG_PATH, "w") as f:
        config.write(f)