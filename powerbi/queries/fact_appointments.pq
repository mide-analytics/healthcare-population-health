// fact_appointments - Power Query M (DataFolder = folder holding the processed CSVs)
let
    Source = Csv.Document(File.Contents(DataFolder & "fact_appointments.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    BlanksToNull = Table.ReplaceValue(Promoted, "", null, Replacer.ReplaceValue, Table.ColumnNames(Promoted)),
    Typed = Table.TransformColumnTypes(BlanksToNull, {{"month_start", type date}, {"practice_code", type text}, {"appt_mode", type text}, {"hcp_type", type text}, {"booking_band", type text}, {"urgency", type text}, {"urgent", Int64.Type}, {"appointments", Int64.Type}, {"attended", Int64.Type}, {"dna", Int64.Type}, {"unknown_status", Int64.Type}}, "en-US")
in
    Typed
