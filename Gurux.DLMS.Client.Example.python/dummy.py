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

# pylint: disable=too-few-public-methods,broad-except
class sampleclient:
    @classmethod
    def main(cls, args):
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
            settings.media.open()
            Energy,RTC=CalEnergy_RTC()
                    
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

def CalEnergy_RTC():
    settings = GXSettings()
    reader = GXDLMSReader(
                settings.client,
                settings.media,
                settings.trace,
                settings.invocationCounter,
            )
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
            Energy_kWh = reader.read(obj, v)
            reader.showValue(v, Energy_kWh)
            #Calculate Meter RTC
            obj = settings.client.objects.findByLN(ObjectType.NONE, '0.0.1.0.0.255')
            if obj is None:
                raise Exception("Unknown logical name:" + k)
            Meter_RTC = reader.read(obj, 2)
            reader.showValue(2, Meter_RTC)
        if settings.outputFile:
                    settings.client.objects.save(settings.outputFile)
    return Energy_kWh, Meter_RTC
if __name__ == "__main__":
    sampleclient.main(sys.argv)
