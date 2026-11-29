'''Select and install a gameserver'''
import os

def run():
        if os.path.exists('/etc/gameserver/installation.done'):
                console.msgbox('Info', 'Game Server is already installed.')
                return

        console.msgbox('Game Server Installer',
                       'Some game servers require basic configuration, such as setting the server name. '
                       'You might be prompted for this info during the installation.')
        status = os.system('/usr/local/bin/gameserver-init')
        if status != 0:
                console.msgbox('Game Server Installer',
                               'Installation failed. Check the installation output and try again.')
        elif os.path.exists('/etc/gameserver/installation.done'):
                console.msgbox('Info', 'Game Server was successfully installed. '
                                       'You can now connect to this server using the IP address shown in the configuration console.')
