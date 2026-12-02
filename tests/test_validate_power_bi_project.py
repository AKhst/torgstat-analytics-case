import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.validate_power_bi_project import (
    validate_measure_formats,
    validate_visual,
    visual_field_references,
)


class ValidateMeasureFormatsTests(unittest.TestCase):
    def test_column_format_does_not_count_as_measure_format(self) -> None:
        lines = [
            "table Example",
            "",
            "\tcolumn created_at",
            "\t\tdataType: dateTime",
            "\t\tformatString: General Date",
            "",
            "\tpartition Example = m",
        ]
        errors: list[str] = []

        validate_measure_formats("Example.tmdl", lines, errors)

        self.assertEqual(errors, [])

    def test_measure_with_one_format_is_valid(self) -> None:
        lines = [
            "table Example",
            "",
            "\tmeasure 'Metric' = SUM ( Example[value] )",
            "\t\tformatString: #,##0",
            "\t\tdisplayFolder: Metrics",
            "",
            "\tcolumn value",
            "\t\tdataType: int64",
            "\t\tformatString: 0",
        ]
        errors: list[str] = []

        validate_measure_formats("Example.tmdl", lines, errors)

        self.assertEqual(errors, [])

    def test_measure_without_format_reports_measure_name(self) -> None:
        lines = [
            "table Example",
            "",
            "\tmeasure 'Missing Format' = SUM ( Example[value] )",
            "\t\tdisplayFolder: Metrics",
            "",
            "\tcolumn value",
            "\t\tdataType: int64",
        ]
        errors: list[str] = []

        validate_measure_formats("Example.tmdl", lines, errors)

        self.assertEqual(
            errors,
            [
                "Example.tmdl: measure 'Missing Format' must have exactly one "
                "formatString, found 0"
            ],
        )


class ValidateVisualTests(unittest.TestCase):
    def test_out_of_bounds_visual_and_unknown_measure_are_reported(self) -> None:
        page = {"name": "Overview", "width": 1600, "height": 900}
        visual = {
            "name": "card",
            "position": {"x": 1560, "y": 24, "width": 200, "height": 100},
            "visual": {
                "query": {
                    "queryState": {
                        "Data": {
                            "projections": [
                                {
                                    "field": {
                                        "Measure": {
                                            "Expression": {
                                                "SourceRef": {"Entity": "_Measures"}
                                            },
                                            "Property": "Missing KPI",
                                        }
                                    }
                                }
                            ]
                        }
                    }
                }
            },
        }
        errors: list[str] = []
        with TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "card" / "visual.json"
            path.parent.mkdir()
            path.write_text(json.dumps(visual), encoding="utf-8")
            validate_visual(path, page, {("Measure", "_Measures"): {"Net USD"}}, errors)

        self.assertEqual(
            errors,
            [
                "Overview/visuals/card/visual.json: position exceeds the page canvas",
                "Overview/visuals/card/visual.json: unknown measure _Measures.Missing KPI",
            ],
        )

    def test_filter_source_alias_resolves_to_its_model_table(self) -> None:
        definition = {
            "filter": {
                "From": [{"Name": "f", "Entity": "invoices", "Type": 0}],
                "Where": [
                    {
                        "Condition": {
                            "In": {
                                "Expressions": [
                                    {
                                        "Column": {
                                            "Expression": {"SourceRef": {"Source": "f"}},
                                            "Property": "is_missing_currency",
                                        }
                                    }
                                ]
                            }
                        }
                    }
                ],
            }
        }

        self.assertEqual(
            list(visual_field_references(definition)),
            [("Column", "invoices", "is_missing_currency")],
        )


if __name__ == "__main__":
    unittest.main()
