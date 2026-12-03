function doPost(e) {
  try {
    if (!e || !e.postData || e.postData.contents.length > 12000) {
      return jsonOutput({ok: false});
    }

    var data = JSON.parse(e.postData.contents);
    var expected = PropertiesService.getScriptProperties()
      .getProperty('ALERTAEDU_MAIL_TOKEN');

    if (!expected || !sameToken(String(data.token || ''), expected)) {
      return jsonOutput({ok: false});
    }

    var to = String(data.to || '').trim();
    var subject = String(data.subject || '');
    var body = String(data.body || '');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(to) ||
        to.length > 254 || !subject || subject.length > 200 ||
        !body || body.length > 10000) {
      return jsonOutput({ok: false});
    }

    MailApp.sendEmail({
      to: to,
      subject: subject,
      body: body,
      name: 'AlertaEdu'
    });
    return jsonOutput({ok: true});
  } catch (error) {
    return jsonOutput({ok: false});
  }
}

function sameToken(actual, expected) {
  if (actual.length !== expected.length) return false;
  var difference = 0;
  for (var i = 0; i < actual.length; i++) {
    difference |= actual.charCodeAt(i) ^ expected.charCodeAt(i);
  }
  return difference === 0;
}

function jsonOutput(value) {
  return ContentService.createTextOutput(JSON.stringify(value))
    .setMimeType(ContentService.MimeType.JSON);
}
