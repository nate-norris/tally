Tally 
 - GUI for report selections
 - allows selection of master file
 - combines preset and master functionality into one excel file


metric presets: excel sheets and jpeg files are problematic with '[]:*?/\' characters. Colons will be converted to their unicode equivalent and all
other characters will be removed from the excel sheet tab.

```
conda install -c gagphil1 ttkthemes
conda install -c conda-forge xlsxwriter
```

ENSURE FY MAIN IS FORMATTED AS NUMBER
always create a copy of master before handing it to tally in case of excel write error

Dependencies:

TODO:
    test packaging again now that dependencies have changes. see if pyinstaller breaks functionality
    update this read me
    package up application with pyinstaller folder as well as single pyinstaller app to run the folder
    delete from outputs folder pdf if no figs
    icon image in windows taskbar (use pyinstaller to package wtih icon since python interpreter will not show)
    pyinstaller current_file and metric_outputs to reference file of originating executable and not __main__?

python 3.8.5
    numpy-1.19.2
    pandas-1.1.3
    python-dateutil-2.8.1
    pytz-2020.1, six-1.15.0
    certifi-2020.6.20 
    cycler-0.10.0 
    kiwisolver-1.2.0 
    matplotlib-3.3.2 
    pillow-8.0.0 
    pyparsing-2.4.7
    et-xmlfile-1.0.1 
    jdcal-1.4.1 
    openpyxl-3.0.5
    XlsxWriter-1.3.7
    xlrd-1.2.0
    ttkthemes 3.1.1
