// dim_condition - Power Query M (DataFolder = folder holding the processed CSVs)
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_condition.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"condition_code", type text}, {"condition", type text}, {"denominator_basis", type text}, {"indicator", type text}, {"condition_order", Int64.Type}, {"has_indicator", Int64.Type}, {"indicator_label", type text}}, "en-US")
in
    Typed
