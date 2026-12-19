"""

\file            local_if.py
\brief           Serial interface management for BrailleRAP communication


Permission is hereby granted, free of charge, to any person
obtaining a copy of this software and associated documentation
files (the "Software"), to deal in the Software without restriction,
including without limitation the rights to use, copy, modify, merge,
publish, distribute, sublicense, and/or sell copies of the Software,
and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS LICENSED UNDER
                GNU GENERAL PUBLIC LICENSE
                    Version 3, 29 June 2007

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE
AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.

This file is part of BrailleRAPPortal software.

SPDX-FileCopyrightText: 2026 Stephane GODIN <stephane@braillerap.org>

SPDX-License-Identifier: GPL-3.0

"""

import os
import json
import time
import serial.tools.list_ports

class SerialStatus:
    Ready = 0
    Busy = 2

class PrintStatus:
    def __init__(self):
        self.status = {
            "message":"",
            "status": 0
        }


    def setMessage (self, message):
        self.status['message'] = message

    def setStatus (self, status):
        self.status['status'] = status

    def getjson (self):
        return json.dumps (self.status)

COM_TIMEOUT =   5  #Communication timeout with device controller (Marlin)
class SerialPrint:
    def __init__(self):
        self.serial_status = SerialStatus.Ready
        self.cancel_print = False

    def remove_comment(self, string):
        """Remove comments from GCode if any"""
        if string.find(';') == -1:
            return string
        return string[:string.index(';')]

    def PrintGcode(self, gcode, comport):

        status = PrintStatus()

        print("Opening Serial Port", comport)
        try:
            self.cancel_print = False
            if self.serial_status == SerialStatus.Busy:
                print("Printer busy")
                status.setMessage ("Print in progress :")
                status.setStatus (1)
                return status.getjson ()

            self.serial_status = SerialStatus.Busy
            with serial.Serial(comport, 250000, timeout=2, write_timeout=2) as Printer:
                print(comport, "is open")

                # Hit enter a few times to wake up
                #print(comport, "cleanup")
                Printer.write(str.encode("\r\n\r\n"))   #cleanup

                time.sleep(1) # Wait for initialization
                Printer.flushInput()  # Flush startup text in serial input
                #print("Sending GCode")
                gcodelines = gcode.split("\r\n")
                for line in gcodelines:
                    cmd_gcode = self.remove_comment(line)
                    cmd_gcode = (
                        cmd_gcode.strip()
                    )  # Strip all EOL characters for streaming
                    if cmd_gcode.isspace() is False and len(cmd_gcode) > 0:
                        print("Sending: " + cmd_gcode)
                        Printer.write(
                            cmd_gcode.encode() + str.encode("\n")
                        )  # Send g-code block
                        # Wait for response with carriage return
                        tbegin = time.time()
                        while True:
                            grbl_out = Printer.readline()
                            print(grbl_out.strip().decode("utf-8"))
                            if str.encode("ok") in grbl_out:
                                break
                            if len(grbl_out) > 0:
                                tbegin = time.time()
                            if time.time() - tbegin > COM_TIMEOUT:
                                raise Exception("Timeout in printer communication")

                    if self.cancel_print:
                        Printer.write(
                            str.encode("M84;\n") # disable motor
                        )
                        Printer.readline()
                        break
                print("End of printing")
                Printer.close()
        except Exception as e:
            print(e)
            self.serial_status = SerialStatus.Ready
            status.setMessage ("Printing error :" + str(e))
            status.setStatus (1)
            return status.getjson ()



        self.serial_status = SerialStatus.Ready
        return status.getjson ()

    def CancelPrint(self):
        self.cancel_print = True
        print ("Printing canceled")
        return
