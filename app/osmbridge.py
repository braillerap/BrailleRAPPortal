import json
from osm import OSMprocess
from osm import OSMprocessStreet
from osm import OSMutils

class OSMBridge:
    def __init__(self):
        self.osmt = OSMprocess.Osmprocess()
        self.osms = OSMprocessStreet.OSMprocessStreet()
        self._window = None

    def GetISO639_country_code (self) -> []:
        """
        The method return an array of ISO 639 country codes
        
        """
        list = OSMutils.omsutils_get_iso639_code ()
        
        return list

    def ReadTransportData (self, city, transport_type, iso639_city_code, place_id):
        """
        The method build an overpass query and read public transport data
        """
        ret = self.osmt.ReadTransportData (city, transport_type, iso639_city_code, place_id)
        print ("ReadTransportData", ret)
        if ret == 0:
            ret = self.osmt.ReadTransportData (city, transport_type, iso639_city_code, place_id, direct=True)
        
        js = json.dumps (ret)
        return js


    def GetTransportLines (self) -> str:
        """
            The method return a json string, which contain the names of transport lines read from
            a previous call to ReadTransportData ()
        """
        ret = self.osmt.GetTransportDataLineList ()
        print ("ret", ret, type(ret))
        resstr = json.dumps (ret,  ensure_ascii=False)
        print ("GetTransportLineList", resstr)
        return resstr

    def GetTransportDataSvg (self, linelist, drawstation, linestrategy, polygon):
        """
        
        """
        print ("GetTransportSVG", linelist, drawstation, int(linestrategy), type(linestrategy))

        svg = self.osmt.GetTransportDataSvg (linelist, drawstation, int(linestrategy), polygon)
        print ("GetTransportSVG svg size", len(svg))
        return svg

    def GetTransportData (self, linelist, drawstation, linestrategy, polygon):
        linearray = json.loads (linelist)
        #print ("json decoded", linearray )
        svg = self.GetTransportDataSvg (linearray, drawstation, linestrategy, polygon)
        liststation = self.osmt.GetTransportDataStations (linearray)

        str = json.dumps({"svg": svg, "stations": liststation}, ensure_ascii=False)
        return str

    def GetTransportSVGbase64 (self):
        svg = self.osmt.get_svg ()
        return svg



    def ReadStreetMapData (self, latitude, longitude, radius, building, footpath, polygon, includeWater, cliping):
        street_data = self.osms.ReadStreetMapData (latitude, longitude, radius)
        print ("building", building, "footpath", footpath, "polygon", polygon)
        svg = self.osms.GetStreetMapSVG (street_data, latitude, longitude, building, footpath, polygon,includeWater, cliping)
        
        return svg