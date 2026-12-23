"""Surface library shared between Blender and Unreal. Units are metres."""
# name, tile width, source scan, normal strength, mean linear brightness, mix, models
profiles=[
 ('Bark',1.8,'bark_brown_02',.88,.103,.83,'Cypress LiveOak'),
 ('Riverbank',3.4,'brown_mud_leaves_01',.75,.118,.77,'Banks Earthwork'),
 ('SaltMarsh',5.1,'aerial_beach_02',.67,.139,.78,'Dunes Shoal'),
 ('Square',4.2,'sparse_grass',.7,.064,.63,'Crescent'),
 ('StubbleField',3.6,'withered_grass',.84,.312,.8,'ChalmetteFields'),
 ('Leaf',.32,'sparse_grass',.18,.064,.26,'LilyBed Palmetto Sedges Stubble Understory'),
 ('CypressWood',1.5,'rough_wood',.56,.126,.72,'Paddle Pirogue Thwart'),
 ('Shipwright',2.4,'rough_wood',.49,.126,.64,'Launch Sweep Gunboat DeckTrim USDeck'),
 ('Carpentry',2.25,'rough_wood',.62,.126,.74,'Cargo Wharf Tackle FishingCamp Gabion'),
 ('Forged',.67,'rusty_metal_02',.42,.314,.37,'Battery CarriageTrim Swivel'),
 ('Limewash',2.3,'white_plaster_02',.56,.245,.84,'Cathedral CivicHall Shop0 Shop1 Shop2 Shop3'),
 ('Canvas',.85,'rough_linen',.39,.402,.52,'Market Colors CanvasTent Ensign'),
 ('Leather',.41,'brown_leather',.47,.15,0,'BootL BootR'),
 ('Skin',.46,'brown_leather',.084,.15,0,'Head Portrait0 Portrait1 Portrait2 Portrait3 Forearm'),
 ('Broadcloth',.49,'rough_linen',.31,.402,.41,'Coat CuffL CuffR BreechesL BreechesR SleeveL SleeveR'),
 ('Uniform',.61,'rough_linen',.29,.402,.39,'Fusilier Infantry Militia Regular AmericanLeg BritishLeg'),
 ('Harbor',.68,'rough_linen',.31,.402,.39,'Resident0 Resident1 Resident2 Resident3'),
 ('Workwear',.57,'rough_linen',.27,.402,.38,'Boarder Deckhand Gunner Oarsman0 Oarsman1 Lookout Mate Shirt0 Shirt1 Thwarts0 Thwarts1'),
 ('Plumage',.39,'rough_linen',.17,.402,.19,' '.join('Heron%02d'%i for i in range(24)))
]
by_mesh={m:row for row in profiles for m in row[-1].split()}
assert len(by_mesh)==sum(len(row[-1].split()) for row in profiles)==99
