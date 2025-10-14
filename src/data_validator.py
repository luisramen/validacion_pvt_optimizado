# -*- coding: utf-8 -*-
"""
Data Validator Module

Validates DataFrames before calculations to ensure data quality and integrity.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum


class ValidationLevel(Enum):
    """Validation severity levels."""
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


@dataclass
class ValidationResult:
    """Container for validation results."""
    level: ValidationLevel
    message: str
    column: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class DataFrameValidator:
    """
    Comprehensive DataFrame validator for PVT data.
    
    Validates data quality including:
    - Empty DataFrame checks
    - Missing values detection
    - Data type validation
    - Range validation
    - Duplicate detection
    """
    
    def __init__(self, df: pd.DataFrame, name: str = "DataFrame"):
        """
        Initialize validator.
        
        Args:
            df: DataFrame to validate
            name: Name identifier for the DataFrame
        """
        self.df = df
        self.name = name
        self.results: List[ValidationResult] = []
        
    def validate_not_empty(self) -> bool:
        """
        Validate that DataFrame is not empty.
        
        Returns:
            True if DataFrame has data, False otherwise
        """
        if self.df is None:
            self.results.append(ValidationResult(
                level=ValidationLevel.ERROR,
                message=f"{self.name} is None"
            ))
            return False
            
        if self.df.empty:
            self.results.append(ValidationResult(
                level=ValidationLevel.ERROR,
                message=f"{self.name} is empty (no rows)"
            ))
            return False
            
        if len(self.df.columns) == 0:
            self.results.append(ValidationResult(
                level=ValidationLevel.ERROR,
                message=f"{self.name} has no columns"
            ))
            return False
            
        self.results.append(ValidationResult(
            level=ValidationLevel.INFO,
            message=f"{self.name} has {len(self.df)} rows and {len(self.df.columns)} columns"
        ))
        return True
    
    def validate_missing_values(self, threshold: float = 0.5) -> Dict[str, int]:
        """
        Detect and report missing values.
        
        Args:
            threshold: Maximum allowed proportion of missing values (0-1)
            
        Returns:
            Dictionary with column names and missing value counts
        """
        missing_counts = self.df.isnull().sum()
        missing_dict = missing_counts[missing_counts > 0].to_dict()
        
        if not missing_dict:
            self.results.append(ValidationResult(
                level=ValidationLevel.INFO,
                message=f"{self.name} has no missing values"
            ))
            return {}
        
        total_rows = len(self.df)
        
        for col, count in missing_dict.items():
            proportion = count / total_rows
            percentage = proportion * 100
            
            if proportion > threshold:
                level = ValidationLevel.ERROR
                msg = f"Column '{col}' has {count} missing values ({percentage:.1f}%) - exceeds threshold"
            elif proportion > 0.1:
                level = ValidationLevel.WARNING
                msg = f"Column '{col}' has {count} missing values ({percentage:.1f}%)"
            else:
                level = ValidationLevel.INFO
                msg = f"Column '{col}' has {count} missing values ({percentage:.1f}%)"
            
            self.results.append(ValidationResult(
                level=level,
                message=msg,
                column=col,
                details={'count': count, 'percentage': percentage}
            ))
        
        return missing_dict
    
    def validate_data_types(self, expected_types: Dict[str, type]) -> Dict[str, bool]:
        """
        Validate that columns have expected data types.
        
        Args:
            expected_types: Dictionary mapping column names to expected types
                           (e.g., {'Presión kg/cm2': float, 'Componente': str})
        
        Returns:
            Dictionary with column names and validation status
        """
        validation_status = {}
        
        for col, expected_type in expected_types.items():
            if col not in self.df.columns:
                self.results.append(ValidationResult(
                    level=ValidationLevel.ERROR,
                    message=f"Expected column '{col}' not found in {self.name}",
                    column=col
                ))
                validation_status[col] = False
                continue
            
            actual_dtype = self.df[col].dtype
            is_valid = False
            
            if expected_type == float:
                is_valid = pd.api.types.is_numeric_dtype(actual_dtype)
            elif expected_type == int:
                is_valid = pd.api.types.is_integer_dtype(actual_dtype)
            elif expected_type == str:
                is_valid = pd.api.types.is_string_dtype(actual_dtype) or actual_dtype == object
            elif expected_type == pd.Timestamp:
                is_valid = pd.api.types.is_datetime64_any_dtype(actual_dtype)
            
            validation_status[col] = is_valid
            
            if not is_valid:
                self.results.append(ValidationResult(
                    level=ValidationLevel.WARNING,
                    message=f"Column '{col}' has type {actual_dtype}, expected {expected_type.__name__}",
                    column=col,
                    details={'actual_type': str(actual_dtype), 'expected_type': expected_type.__name__}
                ))
            else:
                self.results.append(ValidationResult(
                    level=ValidationLevel.INFO,
                    message=f"Column '{col}' has correct type {expected_type.__name__}",
                    column=col
                ))
        
        return validation_status
    
    def validate_numeric_ranges(self, ranges: Dict[str, Tuple[Optional[float], Optional[float]]]) -> Dict[str, List[int]]:
        """
        Validate that numeric columns are within expected ranges.
        
        Args:
            ranges: Dictionary mapping column names to (min, max) tuples
                   Use None for unbounded ranges
                   
        Returns:
            Dictionary with column names and indices of out-of-range values
        """
        out_of_range = {}
        
        for col, (min_val, max_val) in ranges.items():
            if col not in self.df.columns:
                self.results.append(ValidationResult(
                    level=ValidationLevel.WARNING,
                    message=f"Column '{col}' not found for range validation",
                    column=col
                ))
                continue
            
            if not pd.api.types.is_numeric_dtype(self.df[col]):
                continue
            
            mask = pd.Series([True] * len(self.df))
            
            if min_val is not None:
                mask &= self.df[col] >= min_val
            if max_val is not None:
                mask &= self.df[col] <= max_val
            
            invalid_indices = self.df[~mask].index.tolist()
            
            if invalid_indices:
                out_of_range[col] = invalid_indices
                range_str = f"[{min_val if min_val is not None else '-∞'}, {max_val if max_val is not None else '∞'}]"
                self.results.append(ValidationResult(
                    level=ValidationLevel.WARNING,
                    message=f"Column '{col}' has {len(invalid_indices)} values outside range {range_str}",
                    column=col,
                    details={'out_of_range_count': len(invalid_indices), 'indices': invalid_indices[:10]}
                ))
            else:
                self.results.append(ValidationResult(
                    level=ValidationLevel.INFO,
                    message=f"Column '{col}' values are within expected range",
                    column=col
                ))
        
        return out_of_range
    
    def validate_required_columns(self, required_columns: List[str]) -> bool:
        """
        Validate that all required columns are present.
        
        Args:
            required_columns: List of column names that must be present
            
        Returns:
            True if all required columns exist, False otherwise
        """
        missing_columns = [col for col in required_columns if col not in self.df.columns]
        
        if missing_columns:
            self.results.append(ValidationResult(
                level=ValidationLevel.ERROR,
                message=f"{self.name} is missing required columns: {missing_columns}",
                details={'missing_columns': missing_columns}
            ))
            return False
        
        self.results.append(ValidationResult(
            level=ValidationLevel.INFO,
            message=f"{self.name} has all required columns"
        ))
        return True
    
    def check_duplicates(self, subset: Optional[List[str]] = None) -> int:
        """
        Check for duplicate rows.
        
        Args:
            subset: List of columns to check for duplicates (None = all columns)
            
        Returns:
            Number of duplicate rows found
        """
        duplicates = self.df.duplicated(subset=subset, keep='first')
        duplicate_count = duplicates.sum()
        
        if duplicate_count > 0:
            self.results.append(ValidationResult(
                level=ValidationLevel.WARNING,
                message=f"{self.name} has {duplicate_count} duplicate rows",
                details={'duplicate_count': duplicate_count}
            ))
        else:
            self.results.append(ValidationResult(
                level=ValidationLevel.INFO,
                message=f"{self.name} has no duplicate rows"
            ))
        
        return duplicate_count
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Generate validation summary.
        
        Returns:
            Dictionary with validation summary statistics
        """
        error_count = sum(1 for r in self.results if r.level == ValidationLevel.ERROR)
        warning_count = sum(1 for r in self.results if r.level == ValidationLevel.WARNING)
        info_count = sum(1 for r in self.results if r.level == ValidationLevel.INFO)
        
        total_cells = len(self.df) * len(self.df.columns) if not self.df.empty else 0
        missing_cells = self.df.isnull().sum().sum() if not self.df.empty else 0
        missing_percentage = (missing_cells / total_cells * 100) if total_cells > 0 else 0
        
        return {
            'dataframe_name': self.name,
            'rows': len(self.df),
            'columns': len(self.df.columns),
            'total_cells': total_cells,
            'missing_cells': missing_cells,
            'missing_percentage': round(missing_percentage, 2),
            'validation_results': {
                'errors': error_count,
                'warnings': warning_count,
                'info': info_count
            },
            'status': 'FAILED' if error_count > 0 else 'PASSED' if warning_count == 0 else 'PASSED_WITH_WARNINGS'
        }
    
    def print_report(self, show_info: bool = False):
        """
        Print validation report to console.
        
        Args:
            show_info: Whether to show INFO level messages
        """
        print(f"\n{'='*80}")
        print(f"VALIDATION REPORT: {self.name}")
        print(f"{'='*80}\n")
        
        summary = self.get_summary()
        
        print(f"Dataset Information:")
        print(f"  - Rows: {summary['rows']}")
        print(f"  - Columns: {summary['columns']}")
        print(f"  - Total cells: {summary['total_cells']}")
        print(f"  - Missing cells: {summary['missing_cells']} ({summary['missing_percentage']}%)")
        print(f"\nValidation Status: {summary['status']}")
        print(f"  - Errors: {summary['validation_results']['errors']}")
        print(f"  - Warnings: {summary['validation_results']['warnings']}")
        print(f"  - Info: {summary['validation_results']['info']}")
        
        print(f"\nDetailed Results:")
        print(f"{'-'*80}")
        
        for result in self.results:
            if not show_info and result.level == ValidationLevel.INFO:
                continue
            
            icon = "X" if result.level == ValidationLevel.ERROR else "!" if result.level == ValidationLevel.WARNING else "i"
            col_str = f" [{result.column}]" if result.column else ""
            print(f"{icon} {result.level.value}{col_str}: {result.message}")
        
        print(f"{'='*80}\n")
    
    def raise_if_errors(self):
        """Raise exception if any ERROR level validations failed."""
        errors = [r for r in self.results if r.level == ValidationLevel.ERROR]
        if errors:
            error_messages = [r.message for r in errors]
            raise ValueError(
                f"Validation failed for {self.name} with {len(errors)} error(s):\n" +
                "\n".join(f"  - {msg}" for msg in error_messages)
            )


def validate_pvt_data(
    data: Dict[str, pd.DataFrame],
    expected_schemas: Optional[Dict[str, Dict[str, type]]] = None,
    raise_on_error: bool = True
) -> Dict[str, Dict[str, Any]]:
    """
    Validate multiple DataFrames at once (convenience function).
    
    Args:
        data: Dictionary of DataFrames to validate
        expected_schemas: Optional dictionary of expected column types for each DataFrame
        raise_on_error: Whether to raise exception on validation errors
        
    Returns:
        Dictionary with validation summaries for each DataFrame
    """
    summaries = {}
    
    for name, df in data.items():
        validator = DataFrameValidator(df, name)
        validator.validate_not_empty()
        validator.validate_missing_values(threshold=0.5)
        
        if expected_schemas and name in expected_schemas:
            validator.validate_data_types(expected_schemas[name])
        
        validator.check_duplicates()
        validator.print_report(show_info=False)
        summaries[name] = validator.get_summary()
        
        if raise_on_error:
            validator.raise_if_errors()
    
    return summaries


if __name__ == '__main__':
    print("Ejemplo de uso del validador de datos PVT\n")
    
    # Crear DataFrame de prueba
    test_df = pd.DataFrame({
        'Presión kg/cm2': [350.0, 300.0, 250, 200.0, 150.0, 100.0],
        'Bo m3/m3': [1.45, 1.42, 1.38, 1.34, 1.30, 1.25],
        'Rs m3/m3': [180.0, 170.0, 155.0, 140.0, 120.0, 100.0],
        'Temperatura °C': [80.0, 80.0, 80.0, 80.0, 80.0, 80.0]
    })
    
    # Validar
    validator = DataFrameValidator(test_df, "Test PVT Data")
    validator.validate_not_empty()
    validator.validate_missing_values(threshold=0.3)
    
    expected_types = {
        'Presión kg/cm2': float,
        'Bo m3/m3': float,
        'Rs m3/m3': float,
        'Temperatura °C': float
    }
    #validator.validate_data_types(expected_types)
    
    ranges = {
        'Presión kg/cm2': (0, 2000),
        'Bo m3/m3': (1.0, 3.0),
        'Rs m3/m3': (0, 3000)
    }
    #validator.validate_numeric_ranges(ranges)
    
    validator.print_report(show_info=True)
