# -*- coding: utf-8 -*-
"""
Session State Management

Handles Streamlit session state for data persistence across interactions.
"""

import streamlit as st
import pandas as pd
from typing import Dict, Any, Optional


def initialize_session_state():
    """Initialize all session state variables if they don't exist."""
    
    # Data storage
    if 'data' not in st.session_state:
        st.session_state.data = {}
    
    # Test results
    if 'test_results' not in st.session_state:
        st.session_state.test_results = {}
    
    # Selected tests
    if 'selected_tests' not in st.session_state:
        st.session_state.selected_tests = []
    
    # Data availability
    if 'data_availability' not in st.session_state:
        st.session_state.data_availability = {}
    
    # Current view
    if 'current_view' not in st.session_state:
        st.session_state.current_view = 'input'
    
    # File uploaded flag
    if 'file_uploaded' not in st.session_state:
        st.session_state.file_uploaded = False
    
    # Input mode: 'excel' or 'manual'
    if 'input_mode' not in st.session_state:
        st.session_state.input_mode = None
    
    # Validation results
    if 'validation_results' not in st.session_state:
        st.session_state.validation_results = {}
    
    # Execution status
    if 'execution_status' not in st.session_state:
        st.session_state.execution_status = 'idle'  # idle, running, completed, error


def get_data(key: str) -> Optional[pd.DataFrame]:
    """
    Get DataFrame from session state.
    
    Args:
        key: Data key
        
    Returns:
        DataFrame or None if not found
    """
    return st.session_state.data.get(key)


def set_data(key: str, df: pd.DataFrame):
    """
    Store DataFrame in session state.
    
    Args:
        key: Data key
        df: DataFrame to store
    """
    st.session_state.data[key] = df


def clear_data():
    """Clear all data from session state."""
    st.session_state.data = {}
    st.session_state.data_availability = {}
    st.session_state.validation_results = {}


def get_test_result(test_name: str) -> Optional[Dict[str, Any]]:
    """
    Get test result from session state.
    
    Args:
        test_name: Name of the test
        
    Returns:
        Test result dictionary or None
    """
    return st.session_state.test_results.get(test_name)


def set_test_result(test_name: str, result: Dict[str, Any]):
    """
    Store test result in session state.
    
    Args:
        test_name: Name of the test
        result: Test result dictionary
    """
    st.session_state.test_results[test_name] = result


def clear_test_results():
    """Clear all test results from session state."""
    st.session_state.test_results = {}
    st.session_state.execution_status = 'idle'


def is_data_available(key: str) -> bool:
    """
    Check if data is available and valid.
    
    Args:
        key: Data key
        
    Returns:
        True if data exists and is not empty
    """
    return st.session_state.data_availability.get(key, False)


def set_data_availability(key: str, available: bool):
    """
    Set data availability status.
    
    Args:
        key: Data key
        available: Availability status
    """
    st.session_state.data_availability[key] = available


def get_all_data() -> Dict[str, pd.DataFrame]:
    """
    Get all data from session state.
    
    Returns:
        Dictionary of all DataFrames
    """
    return st.session_state.data


def get_all_test_results() -> Dict[str, Dict[str, Any]]:
    """
    Get all test results from session state.
    
    Returns:
        Dictionary of all test results
    """
    return st.session_state.test_results
