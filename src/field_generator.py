#!/opt/venv/bin/ python3

# /!\ pour que le programme fonctionne, il faut qu'il y ait une base de données MongoDB et qu'un user fgenerator avec le password my_password ait été créé au préalable.


"""This program implements différents functionnalities :
- gererates vtk images to visualize the psi_0 function at t=0s.
- Returns the list of RunID already used.
- Saves the initialization of phi_0 and the potential in the database (identified with a RunID.)
"""


import sys
import json 
import hashlib
import argparse
import utilities as utils

from db import *
import copy
from post_processor import *


def dictionnary_hash(json):
    """
    @brief Generates a hash from the given dictionnary
    @param json, the dictionnary
    @return a (string) hash of the dictionnary
    """
    try:
        content = str(json)
        m = hashlib.md5()
        m.update(content.encode('utf-8'))
        return m.hexdigest()
    except:
        utils.logger.error("Issue while calculation the hash. Please contact an admin.")
        return


def main():
    parser = argparse.ArgumentParser(
        description="Field generator tool to initialize or vizualise phi at t=0."
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-l","--list",action='store_true', help="Gives a list of the RunID already used.")
    group.add_argument("-t","--test", type=str, help="From a path to a Json file, generates the VTK images of psi_0 at t=0 s.")
    group.add_argument("-s","--save", type=str, help="From a path to a Json file, saves the initialised values of psi_0 and the potential.")

    if len(sys.argv) == 1:
        parser.print_help()
        return

    args = parser.parse_args()

    if args.list:
        RunIDs_list = list_RunIDs()
        utils.logger.info("Here is the list of the RunIDs saved in the Database : \n %s " % RunIDs_list)
        return

    # Récupération du path du fichier donné en entrée
    if args.test is not None:
        path_to_json = str(args.test)
    elif args.save is not None:
        path_to_json = str(args.save)
    else:
        utils.logger.error("No file has been loaded. Please use -h for help.")
        return
    
    # Récupération des informations du JSON dans un dictionnaire
    try:
        with open(path_to_json, mode="r", encoding="utf-8") as read_file:
            my_json = json.load(read_file)
    except FileNotFoundError as e:
        utils.logger.error("The path you have given is not valid.")
        return
    except:
        utils.logger.error("An issue has occured while decoding the json file. Please check the example files in json/examples.")
    
    try:
        # définition des variables temporelles
        tmin = my_json["time"]["t0"]
        tmax = my_json["time"]["tf"]
        dt = my_json["time"]["dt"]
        # Définition des variables spatiales
        xmin = my_json["space"]["x"]["xmin"]
        xmax = my_json["space"]["x"]["xmax"]
        nx = my_json["space"]["x"]["n_x"]
        ymin = my_json["space"]["y"]["ymin"]
        ymax = my_json["space"]["y"]["ymax"]
        ny = my_json["space"]["y"]["n_y"]
        # Récupération du RunID
        RunID = my_json["run"]["RunID"]
    except KeyError as e:
        utils.logger.error("Error due to the json file : a key is missing. Please check the json/examples/ directory to write a correct json file.\n")
        utils.logger.debug("%s" % (e))
        return
    except:
        utils.logger.error("An unknown error has occured when accessing the values of the json file. Please refer to the example file in json/examples/ to create your own json file. Contact an admin if the error persists.")
    # Récupération des paramètres uniquement dans un dictionnaire et le hash du dictionnaire
    try:
        parameters = copy.deepcopy(my_json)
        parameters["run"].pop('RunID')
        hash_parameters = dictionnary_hash(parameters)
    except:
        utils.logger.error("An error has occured by trying to create a deep copy of a dictionnary. Please check your json file or contact an admin if the error persists.")
        return
    
    # Vérification des entrées de l'utilisateur que l'on veuille visualiser ou enregistrer
    try:
        if (tmin >= tmax):
            utils.logger.error("tmin is greater than tmax (tmin = %s > tmax = %s)." % (str(tmin),str(tmax)))
            return
        if (xmin > xmax):
            utils.logger.error("xmin is greater than xmax (xmin = %s > xmax = %s)." % (str(xmin),str(xmax)))
            return
        if (ymin > ymax):
            utils.logger.error("ymin is greater than ymax (ymin = %s > ymay = %s)." % (str(ymin),str(ymax)))
            return
        if (nx <= 0 or ny <= 0):
            utils.logger.error("nx and ny have to be strictly positive. Here nx = %s and ny = %s." % (str(nx),str(ny)))
            return
        if (dt <= 0):
            utils.logger.error("dt has to be strictly positive. Here the value is %s " % str(dt))
        if ((my_json["potential"]["potential_image"]!=None) and (my_json["potential"]["potential_type"]!=None)):
            utils.logger.error("Only one way to initialise potential is required. Please select only one.")
            return
        if (RunID<=0):
            utils.logger.error("The RunID needs to be strictly positive (RunID = %s)." % str(RunID))
            return
    except TypeError:
            utils.logger.error("An issue with the type of a value given in the json file has occured.")
            return


    # Cas où -t est utilisé
    if args.test is not None:
        try:
            create_init_image(path_to_json)
        except:
            utils.logger.error("An error has occured when generating the VTK images. Please verify your json file or contact an admin if the problem persists.")

    # Case où -s est utilisé
    elif args.save is not None:
        try:
            # On teste si le runID déjà enregistré
            if (exist(RunID)):
                utils.logger.error("This RunID (%s) is already used. Please use -l to see the list of RunIDs already used." % str(RunID))
                return
            
            else:
                # On teste si les paramètres sont déjà enregistrés quelque part. Si c'est le cas, on renvoie le RunID correspondant.
                possible_runid = find_parameters(hash_parameters)
                if (possible_runid!=-1):
                    utils.logger.error("This parameters are already used with the RunID %s" % possible_runid)
                    return
                else:
                    # On doit enregistrer les paramètres et les matrices à t=0 des valeurs de phi dans la db
                    (psi_rPart, psi_iPart, v) = utils.initialization(path_to_json)

                    # On enregistre le document qui renseigne le RunID, le json, le hash et le potentiel.
                    save_input(RunID, my_json, hash_parameters, v)

                    # On enregistre la 1ere itétration pour t=0
                    save_psi(RunID, 0.0, psi_rPart, psi_iPart)
                    utils.logger.info("Work has been saved with the RunID %s" % RunID)
        
        except ValueError as e:
            utils.logger.error("ValueError: Error while saving the initialisation in the db. Check the following message to know whre the error comes from.\n")
            return
        except KeyError as e:
            utils.logger.error("Error due to the json file : a key is missing. Please check the json/examples/ directory to write a correct json file.\n")
            return
        except pymongo.errors.OperationFailure as e:
            utils.logger.error("pymongo.errors : Error while saving the initialisation in the db. Check the following message to know whre the error comes from.\n")
            return
        except TypeError:
            utils.logger.error("An issue with the type of a value given in the json file has occured.")
            return
        # On laisse les erreurs
        # except:
        #     utils.logger.error("Error while saving the initialisation in the db. Please verify your json file or contact an admin if the problem persists.")
        #     return
    else:
        parser.print_help()


    return 0

if __name__ == "__main__":
    main()