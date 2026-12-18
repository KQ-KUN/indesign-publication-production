#target "indesign"
(function(){
    var out=Folder(File($.fileName).parent.parent+"/.artifacts/tide-"+new Date().getTime());
    if(!out.create()) return "FAIL output folder";
    var doc, oldUnit=app.scriptPreferences.measurementUnit;
    var pdfKeys = ["pageRange","viewPDF","exportReaderSpreads","cropMarks","bleedMarks","registrationMarks",
        "colorBars","pageInformationMarks","useDocumentBleedWithPDF"], oldPdf = {}, pk;
    for (pk = 0; pk < pdfKeys.length; pk += 1) { oldPdf[pdfKeys[pk]] = app.pdfExportPreferences[pdfKeys[pk]]; }

    try {
        app.scriptPreferences.measurementUnit = MeasurementUnits.MILLIMETERS;
        doc = app.documents.add(); doc.documentPreferences.facingPages = false;
        doc.documentPreferences.pageWidth = "185mm"; doc.documentPreferences.pageHeight = "260mm";
        doc.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.MILLIMETERS;
        doc.viewPreferences.verticalMeasurementUnits = MeasurementUnits.MILLIMETERS;
        doc.viewPreferences.rulerOrigin = RulerOrigin.PAGE_ORIGIN; doc.zeroPoint = [0,0];
        var choices = ["Arial\tRegular","Helvetica\tRegular","Liberation Sans\tRegular","Source Han Sans SC\tRegular"], font, fi;
        for (fi=0;fi<choices.length;fi++) {
            font=app.fonts.itemByName(choices[fi]);
            if(font.isValid && font.status===FontStatus.INSTALLED) break;
        }

        if(fi===choices.length) throw Error("Install Arial or Helvetica Regular");
        doc.metadataPreferences.author="Kyrie Huang";
        doc.metadataPreferences.description="";
        function ink(n,c){return doc.colors.add({name:n,space:ColorSpace.CMYK,model:ColorModel.PROCESS,colorValue:c});}
        var sea=ink("Sound",[92,50,45,40]), mist=ink("Mist",[26,2,16,0]), sun=ink("Ember",[0,71,85,0]), paper=doc.swatches[2];
        var p=doc.pages[0], i;
        function style(n,size,lead,col){
            return doc.paragraphStyles.add({name:n,appliedFont:font,pointSize:size+"pt",leading:lead+"pt",fillColor:col,hyphenation:false,justification:Justification.LEFT_ALIGN});
        }
        var title=style("Masthead",78,84,paper),head=style("Feature",33,38,sea),small=style("Ledger",9,12,sea),white=style("Label",10,14,paper),body=style("Reading",12,17,sea);
        function copy(box,s,st){
            var t=p.textFrames.add({geometricBounds:box});
            t.contents=s;t.parentStory.paragraphs.everyItem().appliedParagraphStyle=st;
            doc.recompose();if(t.overflows) throw Error("Overset "+s.substring(0,12));
        }
        function shape(b,c,round){
            var r=round?p.ovals.add():p.rectangles.add();
            r.geometricBounds=b;r.fillColor=c;r.strokeWeight=0;
        }
        function printBlock(x,y,w,h,c,k){
            shape([y,x,y+h,x+w],c);
            var d=Math.min(w,h)*0.38, a=x+w*k;
            shape([y+h*.1,a,y+h*.1+d,a+d],sun,true);
            for(var j=0;j<12;j++){
                var top=y+h*(.49+j*.042);
                shape([top,x,top+h*(.004+j*.0024),x+w],c===sea?mist:sea);
            }
        }
        shape([0,0,260,185],sea);
        printBlock(0,62,185,164,sea,.51);
        copy([14,14,25,170],"A JOURNAL OF ISLAND LIFE                                     01   /   APRIL",white);
        copy([27,12,65,177],"Low Tide",title);
        copy([235,14,252,173],"FIELD NOTES     /     The road that keeps its own hours",white);
        p=doc.pages.add();
        copy([15,16,26,169],"LOW TIDE      /      FIELD NOTES                                                        02",small);
        copy([35,15,62,175],"The six o’clock road",head);
        printBlock(16,65,153,59,mist,.17);
        copy([128,16,141,169],"01    /    North crossing at first light. The last strip of water lies beside the jetty.",small);
        copy([151,16,246,89],"At six, Nell rolls her bicycle down to the last house on Gull Street. From there she can see the white tops of the posts that mark the road across the bay.\r\rShe waits for the third post to show its red band. By then the water has drained from the dip where she lost a shoe last spring.",body);
        copy([151,96,246,169],"The bakery on the other bank opens when she arrives. There is no hour painted on the door. A brass bell hangs from the handle, low enough for a child to reach.\r\rThis morning a boy is already there. He has brought a bag of apples and a list of names for the Sunday loaves.",body);
        p=doc.pages.add();
        copy([15,16,26,169],"LOW TIDE      /      THE PRINT ROOM                                                 03",small);
        copy([35,15,61,175],"A day in two prints",head);
        printBlock(16,67,100,102,sea,.15);printBlock(121,67,48,102,mist,.42);
        copy([174,16,197,169],"Left: The ferry steps at noon.\rRight: The last crossing before dusk.",small);
        copy([207,16,252,160],"By evening the red band is gone. Nell leaves a loaf on the windowsill of the last house and wheels her bicycle up the hill.",body);
        doc.save(File(out+"/Low-Tide.indd"));
        app.pdfExportPreferences.pageRange = PageRange.ALL_PAGES;
        app.pdfExportPreferences.viewPDF = false; app.pdfExportPreferences.exportReaderSpreads = false;
        app.pdfExportPreferences.cropMarks = false; app.pdfExportPreferences.bleedMarks = false;
        app.pdfExportPreferences.registrationMarks = false; app.pdfExportPreferences.colorBars = false;
        app.pdfExportPreferences.pageInformationMarks = false; app.pdfExportPreferences.useDocumentBleedWithPDF = false;

        doc.exportFile(ExportFormat.PDF_TYPE,File(out+"/Low-Tide.pdf"),false);
        return "PASS "+out.fsName;
    } catch(e){return "FAIL "+e.message+" line "+e.line;}
    finally {
        app.scriptPreferences.measurementUnit=oldUnit;
        for(pk=0;pk<pdfKeys.length;pk++) app.pdfExportPreferences[pdfKeys[pk]]=oldPdf[pdfKeys[pk]];
    }
}());
