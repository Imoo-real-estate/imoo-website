// IMOO — تسجيل العملاء من الموقع في Google Sheet
// 1) افتحي شيت جديد > Extensions > Apps Script > الصقي الكود ده
// 2) Deploy > New deployment > Web app > Execute as: Me > Who has access: Anyone
// 3) انسخي رابط الـ Web app وحطيه في LEADS_WEBHOOK جوه index.html
function doPost(e) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
  if (sh.getLastRow() === 0) sh.appendRow(['التاريخ','الاسم','الموبايل','أنسب وقت','الميزانية','مهتم بـ','المصدر']);
  var d = JSON.parse(e.postData.contents);
  sh.appendRow([new Date(), d.name, "'" + d.phone, d.time, d.budget, d.interest, d.source]);
  return ContentService.createTextOutput('ok');
}
