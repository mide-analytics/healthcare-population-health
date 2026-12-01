// fact_vaccination - Power Query M (DataFolder = folder holding the processed CSVs)
let
    Source = Csv.Document(File.Contents(DataFolder & "fact_vaccination.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"month_start", type date}, {"practice_code", type text}, {"programme", type text}, {"is_flu", Int64.Type}, {"season", type text}, {"season_month_num", type number}, {"season_month", type text}, {"eligible", Int64.Type}, {"vaccinated", Int64.Type}}, "en-US")
in
    Typed
