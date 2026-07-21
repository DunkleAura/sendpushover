#!/usr/bin/env python3
# -*- coding: utf8 -*-
# vim: tabstop=4 shiftwidth=4 softtabstop=4
## :set ts=4 sw=4 sts=4
import os
import sys

from urllib.parse import urlparse, urlencode
import ssl, http.client
import json
import configparser

# Links
# * https://pushover.net/api
# * https://pushover.net/faq

config = configparser.ConfigParser()
config.read( [ '/etc/sendpushoverrc', 'sendpushover.cfg', os.path.expanduser( '~/.sendpushoverrc' ) ] )

class Pushover:
	version = '0.3'
	appname = 'sendpushover'
	token = None
	user = None
	url = 'https://api.pushover.net/1/messages.json'


	def __init__( self ):
		self.isQuiet = False
		self.isDebug = False

		# Read API TOKEN from ENV or config file
		if 'PUSHOVER_TOKEN' in os.environ:
			self.token = os.environ[ 'PUSHOVER_TOKEN' ]
			self.debug( 'ENV: TOKEN' )
		elif config.has_option( 'api', 'token' ):
			self.token = config.get( 'api', 'token' )
			self.debug( 'CONFIG: TOKEN' )

		# Read USER KEY from ENV or config file
		if 'PUSHOVER_USER' in os.environ:
			self.user = os.environ[ 'PUSHOVER_USER' ]
			self.debug( 'ENV: USERKEY' )
		elif config.has_option( 'api', 'user' ):
			self.user = config.get( 'api', 'user' )
			self.debug( 'CONFIG: USERKEY' )


	def end( self ):
		sys.exit(0)


	def run( self ):
		self.setup_argparse()
		self.debug( 'run: begin' )

		if self.args.user == None:
			self.parser.print_usage( sys.stderr )
			self.error( 'Please specify a userkey' )

		if self.args.message == None:
			self.parser.print_usage( sys.stderr )
			self.error( 'Please specify a message' )

		data = {}
		data['token'] = self.token
		data['user'] = self.args.user
		data['message'] = self.args.message

		if self.args.priority != 0:
			data['priority'] = self.args.priority

		if self.args.sound != 'default':
			data['sound'] = self.args.sound

		if self.args.title:
			data['title'] = self.args.title

		if self.args.device:
			data['device'] = self.args.device

		if self.args.url:
			data['url'] = self.args.url
		if self.args.url_title:
			data['url_title'] = self.args.url_title


		url = Pushover.url
		self.debug( 'notify: url: %s', url )
		self.debug( 'notify: data: %s', data )

		status, data = self.httppost( url, data )

		if status == 200:
			self.log( 'Notification sent' )
		elif status >= 400 and status <= 499:
			self.error( '400 your input was invalid' )
		elif status == 500:
			self.error( 'Unable to connect to API' )
		else:
			self.error( 'Unknown error: %s', ( status ) )


	def setup_argparse( self ):
		self.debug( 'setup_argparse: begin' )

		import argparse
		"""Parsing options given to sendpushover"""
		desc = """This Application is useful to send a pushover.net notification via shell commando."""
		epilog = """Example:
  * Send a Notification to the Default Provider
    $ %(prog)s -s "My Title" -m "My Message" abc123
"""

		parser = argparse.ArgumentParser( description=desc, epilog=epilog, formatter_class=argparse.RawDescriptionHelpFormatter )
		parser.set_defaults( quiet=self.isQuiet, debug=self.isDebug, user=self.user, title=Pushover.gentitle(), priority=0, sound='default' )

		version = '%(prog)s ' + Pushover.version
		parser.add_argument( '-V', '--version', action='version', version=version )

		group0 = parser.add_mutually_exclusive_group()
		group0.add_argument( '-q', '--quiet', help="be vewwy quiet (I'm hunting wabbits)", default=False, action='store_true', dest='quiet' )
		group0.add_argument( '-v', '--verbose', help='make lots of noise', default=False, action='store_true', dest='debug' )

		parser.add_argument( '-m', '--message', help='The message to display to the user. This message should be at a maximum somewhere around 140 characters in length. Longer messages will be truncated depending on the client receiving it.', dest='message' )
		parser.add_argument( '-u', '--user', help='The users the user/group key (not e-mail address) of your user (or you) to send the notification to.', dest='user' )

		parser.add_argument( '-s', '--title', help="The user or application sending the notification. [default: \"%(default)s\"]", dest='title' )
		parser.add_argument( '-p', '--priority', type=int, metavar='N', help="The priority of the notification. [default: \"%(default)s\"]", dest='priority' )

		parser.add_argument( '--device', help="your user's device name to send the message directly to that device, rather than all of the user's devices", dest='device' )
		parser.add_argument( '--url', help='A supplementary URL to show with your message', dest='url' )
		parser.add_argument( '--url-title', metavar='URL-TITLE', help='A title for your supplementary URL, otherwise just the URL is shown', dest='url_title' )
		parser.add_argument( '--sound', help="The name of one of the sounds supported by device clients to override the user's default sound choice", dest='sound' )

		self.args = parser.parse_args()
		self.parser = parser

		if self.args.quiet:
			self.isQuiet = True
		if self.args.debug:
			self.isDebug = True

		if self.isDebug:
			self.debug( 'setup_argparse args: %s', self.args )


	def setQuiet( self, quiet = True ):
		self.debug( 'setQuiet: begin set to: %s', quiet )
		self.isQuiet = quiet

	def setDebug( self, debug = True ):
		self.isDebug = debug
		self.debug( 'setDebug: begin set to: %s', debug )

	def httppost( self, url, postdata ):
		self.debug( 'httppost: begin' )

		# App User-Agent
		useragent = '%s/%s' % ( Pushover.appname, Pushover.version )

		# Split the URI
		uri = urlparse( url )

		# encode the postfields
		params = urlencode( postdata )

		self.debug( 'httppost: url: %s', url )
		self.debug( 'httppost: params: %s', params )

		# Fetch URL
		if uri.scheme == 'http':
			conn = http.client.HTTPConnection( uri.hostname, uri.port )
		else:
			context = ssl.create_default_context()
			conn = http.client.HTTPSConnection( uri.hostname, uri.port, context=context )

		header = { 'User-Agent' : useragent, 'Content-type' : 'application/x-www-form-urlencoded' }
		conn.request( 'POST', uri.path, params, headers = header )
		response = conn.getresponse()
		data = response.read().decode()
		data = json.loads( data )
		conn.close()

		# Debug Ausgaben
		self.debug( 'httppost: Response Code: %d Reason: %s', response.status, response.reason )
		self.debug( 'httppost: Response Data: %s', data )

		return response.status, data


	def log( self, msg, *data ):
		if not self.isQuiet:
			print( msg )


	def debug( self, msg, *data ):
		if not self.isQuiet and self.isDebug:
			logstr = msg % data
			print( '%-8s: %s' % ( 'DEBUG', logstr ), file=sys.stderr )


	def error( self, msg, *data ):
		if not self.isQuiet:
			logstr = msg % data
			print( '%-8s: %s' % ( 'ERROR', logstr ), file=sys.stderr )
		sys.exit(1)


	@staticmethod
	def gentitle():
		import socket
		import getpass
		s = '%s@%s' % ( getpass.getuser(), socket.getfqdn() )
		return s


def main():
	pushoversend = Pushover()
	pushoversend.run()


if __name__ ==  '__main__':
	main()

