import os
import shutil
import argparse
import librosa
import soundfile as sf
import concurrent.futures
from tqdm import tqdm # For a visual progress bar

def process_file(file_args):
    """
    Worker function to process a single audio file.
    It checks the sample rate and either copies or resamples the file.

    Args:
        file_args (tuple): A tuple containing (input_path, output_path, filename, target_sr).

    Returns:
        str: A status message for the processed file.
    """
    input_path, output_path, filename, target_sr = file_args
    try:
        # Get the original sample rate without loading the whole audio file
        file_info = sf.info(input_path)
        original_sr = file_info.samplerate
        
        # If sample rate is already the target, copy the file
        if original_sr == target_sr:
            shutil.copy2(input_path, output_path)
            return f"Copied (already {target_sr} Hz): {filename}"
        
        # If sample rate is different, then load, resample, and save
        else:
            audio_data, _ = librosa.load(input_path, sr=original_sr, mono=True)
            resampled_data = librosa.resample(y=audio_data, orig_sr=original_sr, target_sr=target_sr)
            sf.write(output_path, resampled_data, target_sr)
            return f"Resampled ({original_sr} -> {target_sr} Hz): {filename}"

    except Exception as e:
        return f"Error processing {filename}: {e}"

def parallel_process_folder(input_folder, output_folder, target_sr=16000, max_workers=None):
    """
    Orchestrates the parallel processing of .wav files in a folder.

    Args:
        input_folder (str): Path to the folder with original .wav files.
        output_folder (str): Path to the folder to save processed files.
        target_sr (int): The target sample rate.
        max_workers (int, optional): Max number of processes. Defaults to number of CPU cores.
    """
    # Create the output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created output folder: {output_folder}")

    try:
        filenames = [f for f in os.listdir(input_folder) if f.lower().endswith('.wav')]
        if not filenames:
            print("No .wav files found in the input folder.")
            return
    except FileNotFoundError:
        print(f"Error: Input folder not found at '{input_folder}'")
        return

    # Prepare the list of arguments for each file processing task
    tasks = [
        (os.path.join(input_folder, f), os.path.join(output_folder, f), f, target_sr)
        for f in filenames
    ]

    print(f"Starting parallel processing of {len(tasks)} files using up to {max_workers or os.cpu_count()} workers...")

    # Use ProcessPoolExecutor for parallel execution
    with concurrent.futures.ProcessPoolExecutor(max_workers=max_workers) as executor:
        # Use tqdm to create a progress bar
        results = list(tqdm(executor.map(process_file, tasks), total=len(tasks), desc="Processing files"))
    
    # Optionally, print results or error messages after completion
    # for result in results:
    #     if "Error" in result:
    #         print(result)
    os.system(f"mv {input_folder} {input_folder}_ori")
    os.system(f"mv {output_folder} {input_folder}")
    print(f"\nProcessing complete! ✨ All files are in '{output_folder}'.")

    

def main():
    """
    Main function to parse arguments and call the processing function.
    """
    parser = argparse.ArgumentParser(
        description="Efficiently resample or copy .wav files in parallel."
    )

    parser.add_argument("-i", "--input_folder", type=str, required=True,
                        help="Path to the folder with original .wav files. (Required)")
    
    parser.add_argument("-o", "--output_folder", type=str, required=True,
                        help="Path to the folder to save processed .wav files. (Required)")

    parser.add_argument("-sr", "--target_sr", type=int, default=16000,
                        help="The target sample rate in Hz. (Default: 16000)")
    
    parser.add_argument("-w", "--workers", type=int, default=10,
                        help="Number of worker processes to use. (Default: all available CPU cores)")

    args = parser.parse_args()

    parallel_process_folder(args.input_folder, args.output_folder, args.target_sr, args.workers)


if __name__ == '__main__':
    main()