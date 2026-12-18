#target "indesign"
(function () {
    // Read-only: does not create, save, close, or alter any document/preference.
    if (!app.fonts.length || !app.documents || typeof app.documents.add !== "function" ||
        !app.pdfExportPreferences || !app.scriptPreferences || app.modalState) {
        return "FAIL Check installed fonts, modal dialogs and desktop scripting access";
    }
    var families = ["Arial","Helvetica","Liberation Sans","Source Han Sans SC","SimSun"], usable = [], i, f;
    for (i=0;i<families.length;i++) {
        f=app.fonts.itemByName(families[i]+"\tRegular");
        if(f.isValid && f.status===FontStatus.INSTALLED) usable.push(families[i]);
    }
    return "PASS InDesign " + app.version + ";path=" + app.fullName.fsName +
        ";availableRegular="+usable.join(",")+";fonts="+app.fonts.length+";PDF="+String(app.pdfExportPreferences.pageRange)+";add="+typeof app.documents.add+
        ";documents=" + app.documents.length + ";modal=" + String(app.modalState);
}());
