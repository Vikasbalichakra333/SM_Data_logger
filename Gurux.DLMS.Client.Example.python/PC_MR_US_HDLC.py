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
from gurux_serial import GXSerial
from gurux_net import GXNet
from gurux_dlms.enums import ObjectType
from gurux_dlms.objects.GXDLMSObjectCollection import GXDLMSObjectCollection
from GXSettings import GXSettings
from GXDLMSReader import GXDLMSReader
from gurux_dlms.GXDLMSClient import GXDLMSClient
from gurux_common.GXCommon import GXCommon
from gurux_dlms.enums.DataType import DataType
import locale
from gurux_dlms.GXDateTime import GXDateTime
from gurux_dlms.internal._GXCommon import _GXCommon
from gurux_dlms import GXDLMSException, GXDLMSExceptionResponse, GXDLMSConfirmedServiceError, GXDLMSTranslator
from gurux_dlms import GXByteBuffer, GXDLMSTranslatorMessage, GXReplyData
from gurux_dlms.enums import RequestTypes, Security, InterfaceType
from gurux_dlms.secure.GXDLMSSecureClient import GXDLMSSecureClient
import time 
from gurux_dlms.objects import GXDLMSObject


try:
    import pkg_resources
    #pylint: disable=broad-except
except Exception:
    #It's OK if this fails.
    print("pkg_resources not found")

#pylint: disable=too-few-public-methods,broad-except
class sampleclient():
    @classmethod
    def main(cls, args):
        global k,i
        try:
            print("gurux_dlms version: " + pkg_resources.get_distribution("gurux_dlms").version)
            print("gurux_net version: " + pkg_resources.get_distribution("gurux_net").version)
            print("gurux_serial version: " + pkg_resources.get_distribution("gurux_serial").version)
        except Exception:
            #It's OK if this fails.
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
            reader = GXDLMSReader(settings.client, settings.media, settings.trace, settings.invocationCounter)
            settings.timeout=60
            settings.media.open()
            k=int(input("Enter how many times you want to read all associations:"))
            Client_Addresses=[16,32,48]
            for Addresses in Client_Addresses:
                settings.client.clientAddress=Addresses
                for read in range(k):
                    if settings.client.clientAddress==32:
                        #settings.client.authentication=settings.client.Authentication.LOW
                        settings.client.authentication=1
                        settings.client.ciphering.security=Security.ENCRYPTION
                        settings.client.ciphering.systemTitle=GXByteBuffer.hexToBytes('7779835253545556')
                        settings.client.password='MOSChip'
                        settings.client.ciphering.blockCipherKey=GXByteBuffer.hexToBytes('31313131313131313131313131313131')
                        #settings.client.ciphering.authenticationKey=GXByteBuffer.hexToBytes('31313131313131313131313131313131')
                        #settings.invocationCounter=1
                        #reader.invocationCounter=65535
                        #settings.invocationCounter='0.0.43.1.2.255'
                        reader.invocationCounter='0.0.43.1.2.255'
                        #GXDLMSObject.validateLogicalName(settings.invocationCounter)
                    elif settings.client.clientAddress==48:
                        settings.client.authentication=2
                        settings.client.ciphering.security=Security.AUTHENTICATION_ENCRYPTION
                        settings.client.ciphering.systemTitle=GXByteBuffer.hexToBytes('7779835253545556')
                        settings.client.password='MOSChip'
                        settings.client.ciphering.blockCipherKey=GXByteBuffer.hexToBytes('31313131313131313131313131313131')
                        settings.client.ciphering.authenticationKey=GXByteBuffer.hexToBytes('31313131313131313131313131313131')
                        #settings.invocationCounter=1
                        #reader.invocationCounter=65535
                        #settings.invocationCounter='0.0.43.1.3.255'
                        reader.invocationCounter='0.0.43.1.3.255'
                        #GXDLMSObject.validateLogicalName(settings.invocationCounter)
                    reader.readAll(settings.outputFile)
                    reader.disconnect()
                    time.sleep(1)
            settings.media.close()
        except (ValueError, GXDLMSException, GXDLMSExceptionResponse, GXDLMSConfirmedServiceError) as ex:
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
            settings.media.close()

if __name__ == '__main__':
   
    sampleclient.main(sys.argv)
