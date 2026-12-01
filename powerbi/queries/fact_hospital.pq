// fact_hospital - Power Query M (DataFolder = folder holding the processed CSVs)
let
    Source = Csv.Document(File.Contents(DataFolder & "fact_hospital.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"month_start", type date}, {"practice_code", type text}, {"category", type text}, {"events", Int64.Type}}, "en-US")
in
    Typed
