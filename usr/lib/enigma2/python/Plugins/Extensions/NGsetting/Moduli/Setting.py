#!/usr/bin/env python
# -*- coding: UTF-8 -*-

# recoded @ lululla 20250507
from re import search
import glob
from shutil import copy, copyfile
from os import listdir, system as os_system, walk, makedirs
from os.path import join, exists, dirname, basename
import sys
import time
import zipfile

import logging
from logging.handlers import RotatingFileHandler


log_dir = '/tmp/NGsetting'
log_file = join(log_dir, 'ngsetting.log')

# Create the directory if it doesn't exist
if not exists(log_dir):
	makedirs(log_dir)

logger = logging.getLogger('NGSetting')
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

file_handler = RotatingFileHandler(
	log_file, maxBytes=1 * 1024 * 1024, backupCount=3, encoding='utf-8'
)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)
stream_handler = logging.StreamHandler()
stream_handler.setFormatter(formatter)
logger.addHandler(stream_handler)


PY3 = sys.version_info.major >= 3
if PY3:
	from urllib.request import urlopen, Request
else:
	from urllib2 import urlopen, Request


try:
	from requests import get
except ImportError:
	pass


DirFolder = dirname(sys.modules[__name__].__file__)


def TimerControl():
	now = time.localtime(time.time())
	Ora = str(now[3]).zfill(2) + ':' + str(now[4]).zfill(2) + ':' + str(now[5]).zfill(2)
	Date = str(now[2]).zfill(2) + '-' + str(now[1]).zfill(2) + '-' + str(now[0])
	return '%s ora: %s' % (Date, Ora)


def StartSavingTerrestrialChannels():

	def ForceSearchBouquetTerrestrial():
		try:
			for file in sorted(glob.glob("/etc/enigma2/*.tv")):
				with open(file, "r") as f:
					content = f.read().strip().lower()

				# Check for specific conditions in the file content
				if 'eeee0000' in content and '82000' not in content and 'c0000' not in content:
					return file
					break
			return None
		except Exception as e:
			logger.exception("Error in ForceSearchBouquetTerrestrial: %s", e)
			return None

	def ResearchBouquetTerrestrial(search):
		for file in sorted(glob.glob("/etc/enigma2/*.tv")):
			f = open(file, "r").read()
			x = f.strip().lower()
			x1 = f.strip()
			if x1.find("#NAME") != -1:
				if x.lower().find(search.lower()) != -1:
					if x.find('eeee0000') != -1:
						return file
						break
		# return

	def SaveTrasponderService():
		TrasponderListOldLamedb = open(DirFolder + '/NGsetting/Temp/TrasponderListOldLamedb', 'w')
		ServiceListOldLamedb = open(DirFolder + '/NGsetting/Temp/ServiceListOldLamedb', 'w')
		Trasponder = False
		inTransponder = False
		inService = False
		try:
			LamedbFile = open('/etc/enigma2/lamedb', 'r')
			while 1:
				line = LamedbFile.readline()
				if not line:
					break
				if not (inTransponder or inService):
					if line.find('transponders') == 0:
						inTransponder = True
					if line.find('services') == 0:
						inService = True
				if line.find('end') == 0:
					inTransponder = False
					inService = False
				line = line.lower()
				if line.find('eeee0000') != -1:
					Trasponder = True
					if inTransponder:
						TrasponderListOldLamedb.write(line)
						line = LamedbFile.readline()
						TrasponderListOldLamedb.write(line)
						line = LamedbFile.readline()
						TrasponderListOldLamedb.write(line)
					if inService:
						tmp = line.split(':')
						ServiceListOldLamedb.write(tmp[0] + ":" + tmp[1] + ":" + tmp[2] + ":" + tmp[3] + ":" + tmp[4] + ":0\n")
						line = LamedbFile.readline()
						ServiceListOldLamedb.write(line)
						line = LamedbFile.readline()
						ServiceListOldLamedb.write(line)
			TrasponderListOldLamedb.close()
			ServiceListOldLamedb.close()
			if not Trasponder:
				os_system('rm -fr ' + DirFolder + '/NGsetting/Temp/TrasponderListOldLamedb')
				os_system('rm -fr ' + DirFolder + '/NGsetting/Temp/ServiceListOldLamedb')
		except Exception as e:
			logger.exception("An error occurred in SaveTrasponderService: %s", e)
		return Trasponder

	def CreateBouquetForce():
		# Open temporary archive file for writing
		WritingBouquetTemporary = open(DirFolder + "/NGsetting/Temp/TerrestrialChannelListArchive", "w")

		# Read first line from the old service list to get the bouquet name
		with open(DirFolder + "/NGsetting/Temp/ServiceListOldLamedb", "r") as f:
			first_line = f.readline()
			if "#NAME" in first_line:
				bouquet_name = first_line.strip()  # get the original bouquet name
				# if it's the terrestrial bouquet, preserve its name
				if "digitale terrestre" in bouquet_name.lower():
					WritingBouquetTemporary.write("%s\n" % bouquet_name)
				else:
					# fallback name if it's not the terrestrial bouquet
					WritingBouquetTemporary.write("#NAME Digitale Terrestre\n")
			else:
				# default name if no #NAME line found
				WritingBouquetTemporary.write("#NAME Digitale Terrestre\n")

		# Append each service line matching terrestrial transponder
		ReadingTempServicelist = open(DirFolder + "/NGsetting/Temp/ServiceListOldLamedb", "r").readlines()
		for jx in ReadingTempServicelist:
			if jx.find("eeee") != -1:
				parts = jx.split(":")
				# write SERVICE line with hexadecimal transponder ID
				WritingBouquetTemporary.write(
					"#SERVICE 1:0:%s:%s:%s:%s:%s:0:0:0:\n" %
					(hex(int(parts[4]))[2:], parts[0], parts[2], parts[3], parts[1])
				)
		WritingBouquetTemporary.close()

	def SaveBouquetTerrestrial():
		NameDirectory = ResearchBouquetTerrestrial('terr')
		if not NameDirectory:
			NameDirectory = ForceSearchBouquetTerrestrial()
		try:
			copyfile(NameDirectory, DirFolder + '/NGsetting/Temp/TerrestrialChannelListArchive')
			return True
		except:
			pass
	Service = SaveTrasponderService()
	if Service:
		if not SaveBouquetTerrestrial():
			CreateBouquetForce()
		return True


def TransferBouquetTerrestrialFinal():

	def RestoreTerrestrial():
		# Find the existing terrestrial bouquet file by name
		for file in listdir("/etc/enigma2/"):
			if search(r"^userbouquet.*\.tv", file):
				with open("/etc/enigma2/" + file, "r") as f:
					content = f.read()
					# check for the terrestrial bouquet name
					if "#NAME Digitale Terrestre" in content:
						return "/etc/enigma2/" + file
		return None

	try:
		# Read the temporary archive lines
		lines = open(DirFolder + "/NGsetting/Temp/TerrestrialChannelListArchive", "r").readlines()
		target_file = RestoreTerrestrial()
		if target_file:
			# Write back, preserving the original #NAME line
			with open(target_file, "w") as out:
				for line in lines:
					if line.lower().startswith("#name"):
						# preserve the exact name line
						out.write(line)
					else:
						out.write(line)
			return True
	except:
		return False


def SearchIPTV():
	iptv_list = []
	for iptv_file in sorted(glob.glob("/etc/enigma2/userbouquet.*.tv")):
		usbq = open(iptv_file, "r").read()
		usbq_lines = usbq.strip().lower()
		if "http" in usbq_lines:
			iptv_list.append(basename(iptv_file))

	if not iptv_list:
		return False
	else:
		return iptv_list


def StartProcess(link, type, Personal):
	logger.info("Avvio processo per: %s", link)

	def LamedbRestore():
		try:
			TrasponderListNewLamedb = open(DirFolder + '/NGsetting/Temp/TrasponderListNewLamedb', 'w')
			ServiceListNewLamedb = open(DirFolder + '/NGsetting/Temp/ServiceListNewLamedb', 'w')
			inTransponder = False
			inService = False
			infile = open("/etc/enigma2/lamedb", 'r')
			while 1:
				line = infile.readline()
				if not line:
					break
				if not (inTransponder or inService):
					if line.find('transponders') == 0:
						inTransponder = True
					if line.find('services') == 0:
						inService = True
				if line.find('end') == 0:
					inTransponder = False
					inService = False
				if inTransponder:
					TrasponderListNewLamedb.write(line)
				if inService:
					ServiceListNewLamedb.write(line)
			TrasponderListNewLamedb.close()
			ServiceListNewLamedb.close()
			WritingLamedbFinal = open("/etc/enigma2/lamedb", "w")
			WritingLamedbFinal.write("eDVB services /4/\n")
			TrasponderListNewLamedb = open(DirFolder + '/NGsetting/Temp/TrasponderListNewLamedb').readlines()
			for x in TrasponderListNewLamedb:
				WritingLamedbFinal.write(x)
			try:
				TrasponderListOldLamedb = open(DirFolder + '/NGsetting/Temp/TrasponderListOldLamedb', 'r').readlines()
				for x in TrasponderListOldLamedb:
					WritingLamedbFinal.write(x)
			except:
				pass
			WritingLamedbFinal.write("end\n")
			ServiceListNewLamedb = open(DirFolder + '/NGsetting/Temp/ServiceListNewLamedb', 'r').readlines()
			for x in ServiceListNewLamedb:
				WritingLamedbFinal.write(x)
			try:
				ServiceListOldLamedb = open(DirFolder + '/NGsetting/Temp/ServiceListOldLamedb', 'r').readlines()
				for x in ServiceListOldLamedb:
					WritingLamedbFinal.write(x)
			except:
				pass
			WritingLamedbFinal.write("end\n")
			WritingLamedbFinal.close()
			logger.info("Setting applicati correttamente!")
			return True
		except Exception as e:
			logger.exception("Errore critico durante l'installazione! %s" % e)
			return False

	def DownloadSettingAgg(link):
		foldsettmp = DirFolder + '/NGsetting/Temp/listaE2.zip'
		tmpe2 = DirFolder + '/NGsetting/Temp/enigma2'
		tmpextr = DirFolder + '/NGsetting/Temp/setting'
		# ee2 = '/etc/enigma2'
		dir_name = '/tmp/unzipped'
		if not exists(tmpe2):
			os_system('mkdir ' + tmpe2)
		if not exists(tmpextr):
			os_system('mkdir ' + tmpextr)
		try:
			logger.info("Downloading settings from: %s" % link)
			if PY3:
				link_zip = get(link)
				with open(foldsettmp, 'wb') as f:
					f.write(link_zip.content)
				logger.info("Download completed successfully.")
			else:
				req = Request(link)
				req.add_header('User-Agent', "VAS14")
				response = urlopen(req)
				link = response.read()
				response.close()
				Setting = open(foldsettmp, 'w')
				Setting.write(link)
				Setting.close()
				logger.info("Download completed successfully.")
			if exists(foldsettmp):
				try:
					logger.info("Extracting the ZIP file...")
					image_zip = zipfile.ZipFile(DirFolder + '/NGsetting/Temp/listaE2.zip')
					image_zip.extractall(tmpextr)
					dir_setting = listdir(tmpextr)
					name_setting = dir_setting[0]
					dir_name = tmpextr + '/' + name_setting
					print('1 dir name=', dir_name)
					for filename in glob.glob(join(dir_name, '*')):
						copy(filename, tmpe2)
					logger.info("Files copied to the enigma2 directory.")
				except:
					if exists(tmpextr):
						cmd = "rm -rf '" + tmpextr + "'"
						os_system(cmd)
					cmd2 = "unzip -o -q '" + foldsettmp + " -d " + tmpextr
					os_system(cmd2)
					for root, dirs, files in walk(tmpextr):
						for name_setting in dirs:
							dir_name = tmpextr + '/' + name_setting
							print('2 dir name=', dir_name)
					for filename in glob.glob(join(dir_name, '*')):
						copy(filename, tmpe2)

				if exists(DirFolder + "/NGsetting/Temp/enigma2/lamedb"):
					logger.info("Settings downloaded and extracted successfully.")
					return True
			return False
		except Exception as e:
			logger.error("Error in downloading or extracting settings: %s" % e)
			return False

	def SaveList(list):
		jw = open('/usr/lib/enigma2/python/Plugins/Extensions/NGsetting/Moduli/NGsetting/SelectBack', 'w')
		for dir, name in list:
			jw.write(dir + '---' + name + '\n')
		jw.close()

	def SavePersonalSetting():
		try:
			os_system('mkdir ' + DirFolder + '/NGsetting/SelectFolder')
			jw = open('/usr/lib/enigma2/python/Plugins/Extensions/NGsetting/Moduli/NGsetting/Select', 'r')
			jjw = jw.readlines()
			jw.close()
			count = 1
			list = []
			for x in jjw:
				try:
					jx = x.split('---')
					newfile = 'userbouquet.NgSetting' + str(count) + '.tv'
					os_system('cp -rf /etc/enigma2/' + jx[0] + ' /' + DirFolder + '/NGsetting/SelectFolder/' + newfile)
					list.append((newfile, jx[1]))
					count += 1
				except:
					pass
			SaveList(list)
		except:
			return
		return True

	def TransferPersonalSetting():
		try:
			jw = open('/usr/lib/enigma2/python/Plugins/Extensions/NGsetting/Moduli/NGsetting/SelectBack', 'r')
			jjw = jw.readlines()
			jw.close()
			for x in jjw:
				try:
					jx = x.split('---')
					os_system("cp -rf " + DirFolder + '/NGsetting/SelectFolder/' + jx[0] + "  /etc/enigma2/")
				except:
					pass
		except:
			pass
		return True

	def CreateUserbouquetPersonalSetting():
		try:
			jw = open('/usr/lib/enigma2/python/Plugins/Extensions/NGsetting/Moduli/NGsetting/SelectBack', 'r')
			jjw = jw.readlines()
			jw.close()
		except:
			pass
		jRewriteBouquet = open("/etc/enigma2/bouquets.tv", 'r')
		RewriteBouquet = jRewriteBouquet.readlines()
		jRewriteBouquet.close()
		WriteBouquet = open("/etc/enigma2/bouquets.tv", "w")
		Counter = 0
		for xx in RewriteBouquet:
			if Counter == 1:
				for x in jjw:
					if x[0].strip() != '':
						try:
							jx = x.split('---')
							WriteBouquet.write('#SERVICE 1:7:1:0:0:0:0:0:0:0:FROM BOUQUET "' + jx[0].strip() + '" ORDER BY bouquet\n')
						except:
							pass
				WriteBouquet.write(xx)
			else:
				WriteBouquet.write(xx)
			Counter += 1
		WriteBouquet.close()

	# added for IPTV
	def KeepIPTV():
		iptv_to_save = SearchIPTV()
		if iptv_to_save:
			for iptv in iptv_to_save:
				os_system("cp -rf /etc/enigma2/" + iptv + " " + DirFolder + "/NGsetting/Temp/enigma2/" + iptv)

	def TransferNewSetting():
		try:
			KeepIPTV()
			os_system("rm -rf /etc/enigma2/lamedb")
			os_system("rm -rf /etc/enigma2/*.radio")
			os_system("rm -rf /etc/enigma2/*.tv")
			os_system('rm -rf /etc/enigma2/*.del')
			os_system("cp -rf " + DirFolder + "/NGsetting/Temp/enigma2/*.tv  /etc/enigma2/")
			os_system("cp -rf " + DirFolder + "/NGsetting/Temp/enigma2/*.radio  /etc/enigma2/")
			os_system("cp -rf " + DirFolder + "/NGsetting/Temp/enigma2/lamedb  /etc/enigma2/")
			if not exists("/etc/enigma2/blacklist"):
				os_system("cp -rf " + DirFolder + "/NGsetting/Temp/enigma2/blacklist /etc/enigma2/")
			if not exists("/etc/enigma2/whitelist"):
				os_system("cp -rf " + DirFolder + "/NGsetting/Temp/enigma2/whitelist /etc/enigma2/")
			os_system("cp -rf " + DirFolder + "/NGsetting/Temp/enigma2/satellites.xml /etc/tuxbox/")
		except:
			return
		return True
	Status = True
	if int(type) == 1:
		SavingProcessTerrestrialChannels = StartSavingTerrestrialChannels()
		os_system('cp -rf /etc/enigma2/ ' + DirFolder + '/NGsetting/enigma2')
	if not DownloadSettingAgg(link):
		os_system('cp -rf ' + DirFolder + '/NGsetting/enigma2/* /etc/enigma2')
		os_system('rm -rf ' + DirFolder + '/NGsetting/enigma2')
		Status = False
	else:
		personalsetting = False
		if int(Personal) == 1:
			personalsetting = SavePersonalSetting()
		if TransferNewSetting():
			if personalsetting:
				if TransferPersonalSetting():
					CreateUserbouquetPersonalSetting()
					os_system('rm -rf ' + DirFolder + '/NGsetting/SelectFolder')
					os_system('mv /usr/lib/enigma2/python/Plugins/Extensions/NGsetting/Moduli/NGsetting/SelectBack /usr/lib/enigma2/python/Plugins/Extensions/NGsetting/Moduli/NGsetting/Select')
			os_system('rm -rf ' + DirFolder + '/NGsetting/enigma2')
		else:
			os_system('cp -rf ' + DirFolder + '/NGsetting/enigma2/* /etc/enigma2')
			os_system('rm -rf ' + DirFolder + '/NGsetting/Temp/*')
			Status = False
		if int(type) == 1 and Status:
			if SavingProcessTerrestrialChannels:
				if LamedbRestore():
					TransferBouquetTerrestrialFinal()
	# os_system('rm -rf ' + DirFolder + '/NGsetting/Temp/*')  # Delete all files and run a rescue reload
	return Status
