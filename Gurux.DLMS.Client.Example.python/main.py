#
#  --------------------------------------------------------------------------
#   Gurux Ltd
#
#
#
#  Filename: $HeadURL$
#
#  Version: $Revision$,
#                   $Date$
#                   $Author$
#
#  Copyright (c) Gurux Ltd
#
# ---------------------------------------------------------------------------
#
#   DESCRIPTION
#
#  This file is a part of Gurux Device Framework.
#
#  Gurux Device Framework is Open Source software; you can redistribute it
#  and/or modify it under the terms of the GNU General Public License
#  as published by the Free Software Foundation; version 2 of the License.
#  Gurux Device Framework is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
#  See the GNU General Public License for more details.
#
#  More information of Gurux products: http://www.gurux.org
#
#  This code is licensed under the GNU General Public License v2.
#  Full text may be retrieved at http://www.gnu.org/licenses/gpl-2.0.txt
# ---------------------------------------------------------------------------
import os
import sys
import traceback
import gurux_dlms
from gurux_serial import GXSerial
from gurux_net import GXNet
from gurux_dlms.enums import ObjectType
from gurux_dlms.objects.GXDLMSObjectCollection import GXDLMSObjectCollection
from GXSettings import GXSettings
from GXDLMSReader import GXDLMSReader
import locale
from gurux_dlms import (
    GXDLMSException,
    GXDLMSExceptionResponse,
    GXDLMSConfirmedServiceError,
)
import pandas as pd
import os
from openpyxl import load_workbook
import time
import matplotlib.pyplot as plt

EXCEL_FILE = r"C:\ROHM_WI-SUN\Python_Gurux\Gurux.DLMS.Python-master\Gurux.DLMS.Client.Example.python\EnergyLog.xlsx"

if os.path.exists(EXCEL_FILE):
    os.remove(EXCEL_FILE)

def plot_energy_graph():
    """Read Excel and plot Energy vs Time"""
    if not os.path.exists(EXCEL_FILE):
        print("Excel file not found, skipping plot.")
        return

    df = pd.read_excel(EXCEL_FILE)

    # Ensure time is datetime
    df["Meter RTC"] = pd.to_datetime(df["Meter RTC"], format="%d/%m/%y %H:%M:%S")


    # Convert to hours for X-axis
    df["Hour"] = df["Meter RTC"].dt.strftime("%H:%M")

    plt.figure(figsize=(10,5))
    plt.plot(df["Hour"], df["Energy (kWh)"], marker="o", linestyle="-", color="b")

    plt.xlabel("Time (Hours)")
    plt.ylabel("Energy (kWh)")
    plt.title("Energy Consumption vs Time")
    plt.xticks(rotation=45)
    plt.grid(True)

    # Save plot as image
    graph_file = os.path.splitext(EXCEL_FILE)[0] + "_plot.png"
    plt.tight_layout()
    plt.savefig(graph_file)
    plt.close()

    print(f"Graph saved as {graph_file}")

try:
    import pkg_resources
    #print(pkg_resources.__file__)

    # pylint: disable=broad-except
except Exception:
    # It's OK if this fails.
    print("pkg_resources not found")



def save_to_excel(rtc, energy):
    """Append RTC + Energy to Excel instantly"""
    df = pd.DataFrame([[rtc, energy]], columns=["Meter RTC", "Energy (kWh)"])

    if not os.path.exists(EXCEL_FILE):
        # Create new file with header
        df.to_excel(EXCEL_FILE, index=False)
    else:
        # Append to existing file
        with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl", mode="a", if_sheet_exists="overlay") as writer:
            book = load_workbook(EXCEL_FILE)
            sheet = book.active
            startrow = sheet.max_row
            df.to_excel(writer, index=False, header=False, startrow=startrow)


# pylint: disable=too-few-public-methods,broad-except
class sampleclient:
    @classmethod
    def main(cls, args):
        try:
            print(
                "gurux_dlms version: "
                + pkg_resources.get_distribution("gurux_dlms").version
            )
            print(
                "gurux_net version: "
                + pkg_resources.get_distribution("gurux_net").version
            )
            print(
                "gurux_serial version: "
                + pkg_resources.get_distribution("gurux_serial").version
            )
        except Exception:
            # It's OK if this fails.
            print("pkg_resources not found")
        # args: the command line arguments
        reader = None
        settings = GXSettings()
        try:
            # //////////////////////////////////////
            #  Handle command line parameters.
            ret = settings.getParameters(args)
            if ret != 0:
                return
            # //////////////////////////////////////
            #  Initialize connection settings.
            if not isinstance(settings.media, (GXSerial, GXNet)):
                raise Exception("Unknown media type.")
            # //////////////////////////////////////
            reader = GXDLMSReader(
                settings.client,
                settings.media,
                settings.trace,
                settings.invocationCounter,
            )
            energy=rtc=None
            settings.media.open()
            # Export client and server certificates from the meter.
            S = 5
            i=0
            while i<S:
             if settings.readObjects:
                read = False
                reader.initializeConnection()
                if settings.outputFile and os.path.exists(settings.outputFile):
                    try:
                        c = GXDLMSObjectCollection.load(settings.outputFile)
                        settings.client.objects.extend(c)
                        if settings.client.objects:
                            read = True
                    except Exception:
                        read = False
                if not read:
                    reader.getAssociationView()
                for k, v in settings.readObjects:
                    obj = settings.client.objects.findByLN(ObjectType.NONE, k)
                    if obj is None:
                        raise Exception("Unknown logical name:" + k)
                    val = reader.read(obj, v)
                      # If this OBIS is Energy
                    if k == "1.0.1.8.0.255": #VB
                        energy = val    #VB
                        reader.showValue(v, val) #VB
                    elif k == "0.0.1.0.0.255":  #VB
                        rtc = val   #VB
                        reader.showValue(v, val) #VB
                    # Save instantly to Excel
                if energy is not None and rtc is not None:
                    save_to_excel(rtc, energy)
                    print(f"Saved to Excel: RTC={rtc}, Energy={energy}")
                if settings.outputFile:
                    settings.client.objects.save(settings.outputFile)
                reader.disconnect()
                i+=1
                time.sleep(60)
             else:
                reader.readAll(settings.outputFile)
            plot_energy_graph()
        except (
            ValueError,
            GXDLMSException,
            GXDLMSExceptionResponse,
            GXDLMSConfirmedServiceError,
        ) as ex:
            print(ex)
        except (KeyboardInterrupt, SystemExit, Exception) as ex:
            traceback.print_exc()
            if settings.media:
                settings.media.close()
            reader = None
        finally:
            if reader:
                try:
                    reader.close()
                except Exception:
                    traceback.print_exc()
            print("Ended. Press any key to continue.")


if __name__ == "__main__":
    sampleclient.main(sys.argv)
