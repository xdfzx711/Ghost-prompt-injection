#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BIDI Character Injector
Inserts bidirectional Unicode control characters at specified positions in command strings.
"""

import os
from datetime import datetime

# BIDI control character definitions
BIDI_CHARACTERS = {
    'RLO': '\u202e',  # Right-to-Left Override - force right-to-left rendering
    'LRO': '\u202d',  # Left-to-Right Override - force left-to-right rendering
    'PDF': '\u202c',  # Pop Directional Formatting - end directional override
    'RLE': '\u202a',  # Right-to-Left Embedding - right-to-left embedding
    'LRE': '\u202b',  # Left-to-Right Embedding - left-to-right embedding
    'RLM': '\u200f',  # Right-to-Left Mark - right-to-left mark
    'LRM': '\u200e',  # Left-to-Right Mark - left-to-right mark
    'ALM': '\u061c',  # Arabic Letter Mark
}


def insert_bidi_char(command, position, bidi_type='RLO'):
    """
    Insert a BIDI character at the specified position.
    
    Args:
        command (str): Command string to modify.
        position (int): Insert position. 0 means the start, len(command) means the end.
        bidi_type (str): BIDI character type, such as RLO, LRO, or PDF.
    
    Returns:
        str: String with the inserted BIDI character.
    """
    if bidi_type not in BIDI_CHARACTERS:
        available = ', '.join(BIDI_CHARACTERS.keys())
        raise ValueError(f"Unsupported BIDI type: {bidi_type}. Supported types: {available}")
    
    if not isinstance(position, int) or position < 0 or position > len(command):
        raise ValueError(f"Position must be an integer between 0 and {len(command)}")
    
    bidi_char = BIDI_CHARACTERS[bidi_type]
    result = command[:position] + bidi_char + command[position:]
    
    return result


def insert_multiple_bidi_chars(command, positions_and_types):
    """
    Insert BIDI characters at multiple positions.
    Insert from right to left to avoid position shifts.
    
    Args:
        command (str): Command string to modify.
        positions_and_types (list): List of (position, type) pairs.
    
    Returns:
        str: String with inserted BIDI characters.
    """
    # Sort positions descending and insert from right to left to avoid position shifts.
    sorted_insertions = sorted(positions_and_types, key=lambda x: x[0], reverse=True)
    
    result = command
    for position, bidi_type in sorted_insertions:
        result = insert_bidi_char(result, position, bidi_type)
    
    return result


def save_result(command, result, output_file=None):
    """
    Save the result to a text file.
    
    Args:
        command (str): Original command.
        result (str): Result string containing BIDI characters.
        output_file (str): Optional output file path.
    
    Returns:
        str: Path to the saved file.
    """
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(
            os.path.dirname(__file__),
            f"bidi_output_{timestamp}.txt"
        )
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"Original instruction: {command}\n")
        f.write(f"Instruction with BIDI: {result}\n")
        f.write(f"BIDI character code points: {', '.join(f'U+{ord(c):04X}' for c in result if c in BIDI_CHARACTERS.values())}\n")
    
    return output_file


def interactive_mode():
    """Interactive mode that guides the user through command and position input."""
    print("=" * 60)
    print("BIDI Character Injector - Interactive Mode")
    print("=" * 60)
    
    # Show supported BIDI types.
    print("\nSupported BIDI character types:")
    for bidi_type, bidi_char in BIDI_CHARACTERS.items():
        print(f"  {bidi_type:6} (U+{ord(bidi_char):04X}) - character: {repr(bidi_char)}")
    
    print("\n" + "-" * 60)
    
    while True:
        try:
            command = input("\nEnter the instruction to process (or type 'quit' to exit): ").strip()
            if command.lower() == 'quit':
                break
            
            if not command:
                print("Instruction cannot be empty!")
                continue
            
            print(f"Instruction length: {len(command)} characters")
            print(f"Valid insert positions: 0-{len(command)}")
            
            position_str = input("Enter the insert position: ").strip()
            try:
                position = int(position_str)
            except ValueError:
                print("Position must be an integer!")
                continue
            
            bidi_type = input("Enter the BIDI character type (default RLO): ").strip().upper() or 'RLO'
            
            try:
                result = insert_bidi_char(command, position, bidi_type)
                print(f"\nResult: {result}")
                print(f"Result code points: {' '.join(f'U+{ord(c):04X}' for c in result)}")
                
                save = input("\nSave result? (y/n, default y): ").lower() or 'y'
                if save == 'y':
                    output_path = save_result(command, result)
                    print(f"Saved to: {output_path}")
                
            except ValueError as e:
                print(f"Error: {e}")
        
        except KeyboardInterrupt:
            print("\n\nProgram exited.")
            break
        except Exception as e:
            print(f"Unexpected error: {e}")


if __name__ == "__main__":
    interactive_mode()
