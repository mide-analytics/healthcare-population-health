// dim_pcn - Power Query M (DataFolder = folder holding the processed CSVs)
let
    Source = Csv.Document(File.Contents(DataFolder & "dim_pcn.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"pcn_id", type text}, {"pcn_name", type text}, {"pcn_short", type text}, {"setting", type text}, {"latitude", type number}, {"longitude", type number}, {"pcn_order", Int64.Type}, {"same_day_hub", Int64.Type}}, "en-US")
in
    Typed
