// dim_practice - Power Query M (DataFolder = folder holding the processed CSVs)
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_practice.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"practice_code", type text}, {"practice_name", type text}, {"practice_short", type text}, {"pcn_id", type text}, {"pcn_short", type text}, {"imd_quintile", Int64.Type}, {"imd_label", type text}, {"core20", Int64.Type}, {"setting", type text}, {"latitude", type number}, {"longitude", type number}, {"list_size_latest", Int64.Type}, {"practice_order", Int64.Type}}, "en-US")
in
    Typed
