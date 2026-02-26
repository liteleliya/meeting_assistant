"""
Keyboard listener module using pynput
Handles global keyboard shortcuts to trigger LLM
"""

import logging
from typing import Callable, Optional
from pynput import keyboard
from pynput.keyboard import Key, KeyCode

import config

logger = logging.getLogger(__name__)


class KeyboardListener:
    """Global keyboard listener for trigger detection"""
    
    def __init__(self, callback: Callable):
        """
        Initialize keyboard listener
        
        Args:
            callback: Function to call when trigger key is pressed
        """
        self.callback = callback
        self.listener: Optional[keyboard.Listener] = None
        self.current_keys = set()
        self.trigger_keys = self._parse_trigger_keys(config.TRIGGER_KEY)
        
    def _parse_trigger_keys(self, trigger_string: str) -> set:
        """
        Parse trigger key combination string
        
        Args:
            trigger_string: String like "ctrl+space" or "ctrl+shift+a"
            
        Returns:
            Set of key objects
        """
        keys = set()
        parts = trigger_string.lower().split('+')
        
        for part in parts:
            part = part.strip()
            
            # Map common key names
            if part == 'ctrl':
                keys.add(Key.ctrl_l)
                keys.add(Key.ctrl_r)
            elif part == 'alt':
                keys.add(Key.alt_l)
                keys.add(Key.alt_r)
            elif part == 'shift':
                keys.add(Key.shift_l)
                keys.add(Key.shift_r)
            elif part == 'cmd' or part == 'command':
                keys.add(Key.cmd_l)
                keys.add(Key.cmd_r)
            elif part == 'space':
                keys.add(Key.space)
            elif part == 'enter':
                keys.add(Key.enter)
            elif part == 'tab':
                keys.add(Key.tab)
            elif part == 'esc':
                keys.add(Key.esc)
            elif len(part) == 1:
                # Single character key
                keys.add(KeyCode.from_char(part))
            else:
                logger.warning(f"Unknown key: {part}")
        
        return keys
    
    def _on_press(self, key):
        """Handle key press event"""
        try:
            self.current_keys.add(key)
            
            # Check if trigger combination is pressed
            if self._is_trigger_active():
                logger.info("Trigger key combination detected")
                try:
                    self.callback()
                except Exception as e:
                    logger.error(f"Error in trigger callback: {e}")
        
        except Exception as e:
            logger.error(f"Error in key press handler: {e}")
    
    def _on_release(self, key):
        """Handle key release event"""
        try:
            if key in self.current_keys:
                self.current_keys.discard(key)
        except Exception as e:
            logger.error(f"Error in key release handler: {e}")
    
    def _is_trigger_active(self) -> bool:
        """Check if current key combination matches trigger"""
        # For modifier combinations, check if any variant is pressed
        for trigger_key in self.trigger_keys:
            if trigger_key not in self.current_keys:
                return False
        return True
    
    def start(self):
        """Start listening for keyboard events"""
        if self.listener is not None:
            logger.warning("Keyboard listener already running")
            return
        
        try:
            self.listener = keyboard.Listener(
                on_press=self._on_press,
                on_release=self._on_release
            )
            self.listener.start()
            logger.info(f"Keyboard listener started (trigger: {config.TRIGGER_KEY})")
        except Exception as e:
            logger.error(f"Failed to start keyboard listener: {e}")
            raise
    
    def stop(self):
        """Stop keyboard listener"""
        if self.listener:
            self.listener.stop()
            self.listener = None
            self.current_keys.clear()
            logger.info("Keyboard listener stopped")
    
    def __enter__(self):
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
