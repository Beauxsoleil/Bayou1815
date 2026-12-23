#include "BayouGuide.h"
#include "Chalmette.h"
#include "LakeBorgne.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Engine/StaticMesh.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "UnrealClient.h"
#include "InputKeyEventArgs.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace {
double Ground(FVector P) {
    const double X=P.X*.01, Y=P.Y*.01;
    const double D=FMath::Abs(Y-5*sin(.052*X)-3*sin(.113*X))-8.6-1.51*cos(.143*X);
    return 100*(FMath::Clamp(D*.32,-1.32,1.13)+.065*sin(X*.74+Y*.91)+.047*sin(2*X-1.1*Y)+.035*sin(.4*X+3*Y));
}
bool Dock(FVector P,double Extra=0) {
    return FMath::Abs(P.X-3100)<94+Extra && P.Y>-929-Extra && P.Y<62+Extra;
}
double FloorAt(FVector P) {
    if(Dock(P)) return 162-FMath::Clamp((P.Y+917)*.152,0.,72.);
    if(FMath::Abs(P.X-3100)<410 && P.Y>-1090 && P.Y<-929) return 164;
    return Ground(P);
}
bool Cabin(FVector P) {
    return FMath::Abs(P.X-3100)<420 && P.Y>-1720 && P.Y<-1050;
}
const FQuat Facing=FRotator(0,180,0).Quaternion();
UStaticMesh* Asset(FString Name) {
    return LoadObject<UStaticMesh>(nullptr,*FString::Printf(TEXT("/Game/Bayou/Models/%s.%s"),*Name,*Name));
}
}
ABayouMode::ABayouMode() {
    DefaultPawnClass=ABayouGuide::StaticClass();
    HUDClass=ABayouHUD::StaticClass();
}
ABayouGuide::ABayouGuide() {
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Guide")));
    Camera=CreateDefaultSubobject<UCameraComponent>(TEXT("View"));
    Camera->SetupAttachment(RootComponent);
    Camera->SetFieldOfView(72);
    auto& Grade=Camera->PostProcessSettings;
    Grade.bOverride_AutoExposureMinBrightness=true;
    Grade.bOverride_AutoExposureMaxBrightness=true;
    Grade.AutoExposureMinBrightness=.8;
    Grade.AutoExposureMaxBrightness=.8;
    Grade.bOverride_AutoExposureBias=true;
    Grade.AutoExposureBias=.25;
    Grade.bOverride_VignetteIntensity=true;
    Grade.VignetteIntensity=.42;
    Grade.bOverride_ColorContrast=true;
    Grade.ColorContrast=FVector4(1,1,1,1.1);
}
void ABayouGuide::BeginPlay() {
    Super::BeginPlay();
    const TCHAR* Names[]={TEXT("Pirogue"),TEXT("Paddle"),TEXT("Coat"),TEXT("Head"),TEXT("BreechesL"),TEXT("BreechesR"),TEXT("BootL"),TEXT("BootR"),TEXT("SleeveL"),TEXT("SleeveR"),TEXT("CuffL"),TEXT("CuffR"),TEXT("Heron00"),TEXT("Thwart")};
    for(auto Name:Names) {
        auto* Part=NewObject<UStaticMeshComponent>(this);
        Part->SetupAttachment(RootComponent);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetStaticMesh(Asset(Name));
        Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Part->RegisterComponent();
        Pieces.Add(Part);
    }
    Pieces[13]->AttachToComponent(Pieces[0],FAttachmentTransformRules::SnapToTargetIncludingScale);
    for(int i=0;i<24;++i) Poses.Add(Asset(FString::Printf(TEXT("Heron%02d"),i)));
    if(GetWorld()->GetMapName().EndsWith(TEXT("NewOrleans"))) Port=5;
    if(GetWorld()->GetMapName().EndsWith(TEXT("GrandeTerre"))) Port=6;
    for(TActorIterator<AStaticMeshActor> It(GetWorld());It;++It) {
        if(It->GetStaticMeshComponent()->GetStaticMesh()==nullptr) continue;
        auto* Mesh=It->GetStaticMeshComponent();
        if(Mesh->GetMaterial(0) && (Mesh->GetMaterial(0)->GetName()==TEXT("M_Ripples") || Mesh->GetMaterial(0)->GetName()==TEXT("M_Lake"))) Water=Mesh->CreateDynamicMaterialInstance(0);
        const auto N=Mesh->GetStaticMesh()->GetName();
        if(N==TEXT("Cypress") || N==TEXT("LiveOak")) Trunks.Add(It->GetActorLocation());
        if(Port) {
            auto Bounds=Mesh->Bounds.GetBox();
            if(N==TEXT("FishingCamp")) Bounds=FBox::BuildAABB(It->GetActorLocation(),FVector(414,325,660));
            if(N.StartsWith(TEXT("Shop")) || N==TEXT("FishingCamp") || N==TEXT("Market") ||
               N==TEXT("Cathedral") || N==TEXT("CivicHall") || N==TEXT("CanvasTent") || N==TEXT("Cargo"))
                Buildings.Add(Bounds.ExpandBy(12.));
            if(N==TEXT("Gunboat")) Boats.Add(Bounds.ExpandBy(64.));
        }
    }
    BoatAngle=18;
    Switch(Mode::Pirogue,Boat);
    if(GetWorld()->GetMapName().EndsWith(TEXT("Chalmette"))) {
        Battle=GetWorld()->SpawnActor<AChalmette>();
        Boat=FVector(-1060,351,0); BoatAngle=0;
        int Entry=UGameplayStatics::GetIntOption(GetWorld()->GetAuthGameMode()->OptionsString,TEXT("View"),2);
        Travel(FMath::Clamp(Entry,2,4));
    }
    if(GetWorld()->GetMapName().EndsWith(TEXT("LakeBorgne"))) {
        Lake=GetWorld()->SpawnActor<ALakeBorgne>();
        Travel(7);
    }
    if(Port) Travel(Port);
#if WITH_EDITOR
    if(!Port && !Lake && !Battle && FParse::Param(FCommandLine::Get(),TEXT("BayouAudit"))) {
        TArray<FString> Files;
        IFileManager::Get().FindFiles(Files,*(FPaths::ProjectContentDir()/TEXT("Bayou/Models/*.uasset")),true,false);
        int Passed=0;
        for(auto& File:Files) {
            auto* Item=Asset(FPaths::GetBaseFilename(File));
            if(Item && Item->GetNumUVChannels(0)>0 && Item->GetMaterial(0) && Item->GetMaterial(0)->GetPathName().StartsWith(TEXT("/Game/Bayou/Surfaces/"))) ++Passed;
            else UE_LOG(LogTemp,Error,TEXT("BAYOU_MODEL failed %s"),*File);
        }
        UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK surface audit %d of %d"),Passed,Files.Num());
    }
#endif
    Pose(0);
}
void ABayouGuide::Switch(Mode Next,FVector Where) {
    State=Next;
    Speed=0;
    Look=0;
    Tilt=Next==Mode::Flight?-17:-6;
    if(Next==Mode::Pirogue) Course=BoatAngle;
    SetActorLocationAndRotation(Where,FRotator(0,Course,0));
}
double ABayouGuide::Coast(FVector P) const {
    double X=P.X*.01,Y=P.Y*.01;
    if(Port==5) return 100*FMath::Clamp(FMath::Max(-Y,Y-126)*.36,-3.,1.46);
    double D=1.-FMath::Square(X/119)-FMath::Square((Y+37-3*sin(X*.092))/39);
    return 100*(FMath::Clamp(D*8.7,-2.,1.26)+.09*sin(X*.3+Y*.5)+.061*sin(X*.88-Y*.66));
}
bool ABayouGuide::Wharf(FVector P,double Extra) const {
    if(P.Y < -570-Extra || P.Y>1078+Extra) return false;
    if(FMath::Abs(P.X)<135+Extra) return true;
    if(Port==5) for(double X:{2400.,4800.,7800.,11200.}) if(FMath::Abs(FMath::Abs(P.X)-X)<135+Extra) return true;
    return false;
}
double ABayouGuide::Objective() const {
    return FVector::Dist2D(GetActorLocation(),FVector(0,Port==5?-6930:-970,0))*.01;
}
double ABayouGuide::Surface(FVector P) const {
    if(Lake) return Lake->Deck(P);
    if(Port) {
        if(!Wharf(P)) return Coast(P);
        return FMath::Max(Coast(P),(Port==5?155.:175.)-FMath::Clamp((P.Y+560.)*.055,0.,41.));
    }
    return Battle?AChalmette::Terrain(P):FloorAt(P);
}
bool ABayouGuide::Blocked(FVector P) const {
    if(Lake) return Lake->Obstacle(P);
    if(Port) return Buildings.ContainsByPredicate([&](const FBox& B){return B.IsInsideXY(P);});
    return Battle?AChalmette::Obstacle(P):Cabin(P);
}
void ABayouGuide::Travel(int Route) {
    if(Route==7) {
        if(!Lake) {UGameplayStatics::OpenLevel(this,TEXT("/Game/Bayou/LakeBorgne"));return;}
        Zoom=1;FirstPerson=false;Lake->View=0;
        Boat=FVector(2260,-450,0);BoatAngle=0;
        Course=26;
        Switch(Mode::Flight,FVector(352,-1460,811));Tilt=-13;
        return;
    }
    if(Route==5 || Route==6) {
        if(Route!=Port) {
            UGameplayStatics::OpenLevel(this,Route==5?TEXT("/Game/Bayou/NewOrleans"):TEXT("/Game/Bayou/GrandeTerre"));return;
        }
        Zoom=1;FirstPerson=false;
        Boat=FVector(281,743,0);BoatAngle=-90;Course=-90;
        FVector Spot(0,524,0);Spot.Z=Surface(Spot);
        Switch(Mode::Walking,Spot);Tilt=-4;
        return;
    }
    if(Route==1 && (Battle||Port||Lake)) {
        UGameplayStatics::OpenLevel(this,TEXT("/Game/Bayou/Barataria"));
        return;
    }
    if(!Battle && Route>1) {
        UGameplayStatics::OpenLevel(this,TEXT("/Game/Bayou/Chalmette"),true,FString::Printf(TEXT("View=%d"),Route));
        return;
    }
    Zoom=1;FirstPerson=false;
    if(Route==1) { Boat=FVector::ZeroVector;BoatAngle=18;Switch(Mode::Pirogue,Boat); }
    if(Route==2) {
        Course=-52;
        FVector Spot(-38,-4300,0);Spot.Z=Surface(Spot);
        Switch(Mode::Walking,Spot);Tilt=-12;
    }
    if(Route==3) {Course=-150;Switch(Mode::Flight,FVector(6300,-12700,1550)); Tilt=-17;}
    if(Route==4) {Course=-22;Switch(Mode::Flight,FVector(-3000,16000,1790)); Tilt=-18;}
}
FVector ABayouGuide::Landing() const {
    const FVector Here=GetActorLocation();
    for(int Radius=0;Radius<=550;Radius+=25) {
        for(int i=0;i<36;++i) {
            FVector P=Here+FRotator(0,Course+i*10,0).Vector()*Radius;
            P.Z=Surface(P);
            if(P.Z<7 || Blocked(P) || Trunks.ContainsByPredicate([&](FVector T){return FVector::Dist2D(T,P)<68;})) continue;
            return P;
        }
    }
    return Here;
}
void ABayouGuide::Control(FKey K) {
    if(K==EKeys::Escape && GetWorld()->WorldType==EWorldType::Game) {
        UKismetSystemLibrary::QuitGame(this,Cast<APlayerController>(GetController()),EQuitPreference::Quit,false);return;
    }
    if(K==EKeys::I) { RouteCard=!RouteCard; HiddenUI=false;return; }
    if(!Battle && !Port && !Lake && K==EKeys::G) Travel(6);
    if(K==EKeys::One) Travel(1);
    if(K==EKeys::Two) Travel(2);
    if(K==EKeys::Three) Travel(3);
    if(K==EKeys::Four) Travel(4);
    if(K==EKeys::Five) Travel(5);
    if(K==EKeys::Six) Travel(6);
    if(K==EKeys::Seven) Travel(7);
    if(Lake) {
        if(K==EKeys::P) {
            if(Lake->Minute>=130) Lake->Minute=0;
            Lake->Paused=!Lake->Paused;
        }
        if(K==EKeys::Left || K==EKeys::Right) Lake->Chapter(K==EKeys::Right?1:-1);
        if(K==EKeys::T) {Lake->Minute=0; Lake->Paused=false;}
        if(K==EKeys::J) Lake->Journal=!Lake->Journal;
        if(K==EKeys::L) Lake->Labels=!Lake->Labels;
        if(K==EKeys::G) Travel(2);
        if(K==EKeys::Q) {
            FVector Spot=Lake->DeckStation();
            FirstPerson=true;Course=12;Zoom=1;
            Switch(Mode::Walking,Spot);Tilt=-7;
        }
        if(K==EKeys::C) {
            const FVector Spots[]={{352,-1460,811},{5320,1580,1090},{11900,0,6750},{-1290,-6760,675},{1590,-138,345}};
            const float Heading[]={26,-151,180,31,9},Pitch[]={-13,-16,-33,-14,-9};
            int I=Lake->View=(Lake->View+1)%UE_ARRAY_COUNT(Spots);
            Course=Heading[I]; Zoom=1;FirstPerson=I==2 || I==4;
            Switch(Mode::Flight,Spots[I]);Tilt=Pitch[I];
        }
    }
    if(Port && K==EKeys::J) ReadNotes=!ReadNotes;
    if(Port && K==EKeys::G && State==Mode::Walking && Objective()<5) Travel(Port==6?5:7);
    if(Battle) {
        if(K==EKeys::G && Battle->Elapsed>=120) Travel(1);
        if(K==EKeys::P) {
            if(Battle->Elapsed>=120) Battle->Seek(0);
            Battle->Paused=!Battle->Paused;
        }
        if(K==EKeys::Left) Battle->Seek(Battle->Elapsed-10);
        if(K==EKeys::Right) Battle->Seek(Battle->Elapsed+10);
        if(K==EKeys::T) {Battle->Seek(0);Battle->Paused=false;}
        if(K==EKeys::J) Battle->Journal=!Battle->Journal;
    }
    if(K==EKeys::H) HiddenUI=!HiddenUI;
    if(K==EKeys::V) FirstPerson=!FirstPerson;
    if(K==EKeys::B || (K==EKeys::E && State==Mode::Walking && FVector::Dist2D(GetActorLocation(),Boat)<610)) Switch(Mode::Pirogue,Boat);
    else if(K==EKeys::F && State!=Mode::Flight) Switch(Mode::Flight,GetActorLocation()+FVector(0,0,345));
    else if((K==EKeys::E && State==Mode::Pirogue) || (K==EKeys::F && State==Mode::Flight)) {
        auto P=Landing();
        if(!P.Equals(GetActorLocation())) Switch(Mode::Walking,P);
        else if(State==Mode::Flight) Switch(Mode::Pirogue,Boat);
    }
}
void ABayouGuide::Tick(float Dt) {
    Super::Tick(Dt);
    auto* PC=Cast<APlayerController>(GetController());
    if(!PC) return;
    Dt=FMath::Min(.06f,Dt);
    Clock+=Dt;
    for(auto K:{EKeys::I,EKeys::Escape,EKeys::F,EKeys::E,EKeys::V,EKeys::H,EKeys::B,EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Q,EKeys::C,EKeys::L,EKeys::G,EKeys::P,EKeys::T,EKeys::J,EKeys::Left,EKeys::Right}) if(PC->WasInputKeyJustPressed(K)) Control(K);
    auto Down=[PC](FKey K){return PC->IsInputKeyDown(K)?1.f:0.f;};
    float DX,DY;
    PC->GetInputMouseDelta(DX,DY);
    if(Clock<.32f || FMath::Abs(DX)>220 || FMath::Abs(DY)>220) {DX=0;DY=0;}
    Look=FMath::UnwindDegrees(Look+DX*.21f);
    Tilt=FMath::Clamp(Tilt+DY*.18f,-74.f,49.f);
    if(PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)) Zoom=FMath::Max(.58f,Zoom-.1f);
    if(PC->WasInputKeyJustPressed(EKeys::MouseScrollDown)) Zoom=FMath::Min(1.65f,Zoom+.1f);
    if(Down(EKeys::R)) { Look=0;Tilt=-10;Zoom=1; }
    bool Fly=State==Mode::Flight, Row=State==Mode::Pirogue;
    const float Turn=Down(EKeys::D)-Down(EKeys::A);
    BankAngle=FMath::FInterpTo(BankAngle,Fly?Turn*23.f:0.f,Dt,4.8f);
    ClimbAngle=FMath::FInterpTo(ClimbAngle,Fly?12.f*(Down(EKeys::SpaceBar)-Down(EKeys::LeftShift)):0.f,Dt,3.7f);
    Course=FMath::UnwindDegrees(Course+Turn*Dt*(Fly?78:Row?54:119));
    float Target=(Down(EKeys::W)-Down(EKeys::S))*(Fly?1620:Row?460:Down(EKeys::LeftShift)?540:246);
    Speed=FMath::FInterpTo(Speed,Target,Dt,Row?1.4f:5.f);
    Cycle+=Dt*(Row?.6+FMath::Abs(Speed)*.009:Fly?6.8:FMath::Abs(Speed)*.036);
    auto P=GetActorLocation();
    FRotator CourseRot(0,Course,0);
    auto Q=P+CourseRot.Vector()*(Speed*Dt);
    if(Lake) {
        Q.X=FMath::Clamp(Q.X,-8500.,22800.);
        Q.Y=FMath::Clamp(Q.Y,-14500.,14500.);
    } else if(Battle) {
        Q.X=FMath::Clamp(Q.X,-8900.,25300.);
        Q.Y=FMath::Clamp(Q.Y,-20600.,19300.);
    } else if(Port) {
        Q.X=FMath::Clamp(Q.X,-12700.,12700.);
        Q.Y=FMath::Clamp(Q.Y,Port==5?-14800.:-9860.,Port==5?10100.:5500.);
    } else {
    Q.X=FMath::Clamp(Q.X,-2200.,11200.);
    Q.Y=FMath::Clamp(Q.Y,-4000.,4000.);
    }
    if(Fly) Q.Z=FMath::Clamp(Q.Z+Dt*640*(Down(EKeys::SpaceBar)-Down(EKeys::LeftShift)),FMath::Max(110.,Surface(Q)+110),(Battle||Port||Lake)?7200.:2650.);
    else if(Row) {
        auto Dir=CourseRot.Vector()*164;
        if(Lake) {
            if(Lake->Hull(Q) || Lake->Hull(Q+Dir) || Lake->Hull(Q-Dir)) Q=P;
        } else if(Port) {
            for(const auto& Tip:{Q,Q+Dir,Q-Dir}) {
                if(Coast(Tip)>-6 || Wharf(Tip,38) || Boats.ContainsByPredicate([&](const FBox& B){return B.IsInsideXY(Tip);})) {Q=P;break;}
            }
        } else if(Battle) {
            if(AChalmette::Terrain(Q)>-18 || AChalmette::Terrain(Q+Dir)>-3 || AChalmette::Terrain(Q-Dir)>-3) Q=P;
        } else if(Ground(Q)>-18 || Ground(Q+Dir)>-3 || Ground(Q-Dir)>-3 || Dock(Q,44) || Dock(Q+Dir,35) || Dock(Q-Dir,35)) Q=P;
        Boat=Q; BoatAngle=Course;
    } else {
        if(Surface(Q)<-4 || Blocked(Q) || Trunks.ContainsByPredicate([&](FVector T){return FVector::Dist2D(T,Q)<57;})) Q=P;
        Q.Z=Surface(Q);
    }
    SetActorLocationAndRotation(Q,CourseRot);
#if !UE_BUILD_SHIPPING
    if(FParse::Param(FCommandLine::Get(),TEXT("BayouAudit"))) {
        ++Check;
        if(Check==1) HiddenUI=true;
        if(Check==80) { Course=-90;Switch(Mode::Walking,FVector(3100,-265,90)); }
        if(Check==124) { Control(EKeys::B);Control(EKeys::F);SetActorLocation(FVector(0,0,1290)); }
        if(Check==65 || Check==115 || Check==160) {
            const FString File=FPaths::ProjectDir()/TEXT("Saved")/(Check==65?TEXT("BayouDawn.png"):Check==115?TEXT("Landing.png"):TEXT("Flight.png"));
            FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(File),false,false);
        }
        auto Send=[&](FKey Key,EInputEvent Kind){
            PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,Kind,FPlatformTime::Cycles64()));
        };
        if(Check==170) {Control(EKeys::B);Send(EKeys::W,IE_Pressed);}
        if(Check==200) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK movement %.1f cm"),Boat.Size2D());
            Send(EKeys::W,IE_Released);
            Boat=FVector(3100,360,0); BoatAngle=-90;
            Switch(Mode::Pirogue,Boat);
            Send(EKeys::E,IE_Pressed);
        }
        if(Check==207) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK dock %d"),State==Mode::Walking && Dock(GetActorLocation()));
            Send(EKeys::E,IE_Released);
            Send(EKeys::F,IE_Pressed);
        }
        if(Check==215) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK fly %d"),State==Mode::Flight);
            Send(EKeys::F,IE_Released); Send(EKeys::B,IE_Pressed);
        }
        if(Check==224) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK board %d"),State==Mode::Pirogue);
            Send(EKeys::B,IE_Released);
            FPlatformMisc::RequestExit(false);
        }

    }
#endif
#if !UE_BUILD_SHIPPING
    if(FParse::Param(FCommandLine::Get(),TEXT("LakeAudit"))) TestLake(PC);
    if(FParse::Param(FCommandLine::Get(),TEXT("PortsAudit"))) TestPorts(PC);
    if(FParse::Param(FCommandLine::Get(),TEXT("ChalmetteAudit"))) TestJourney(PC);
#endif
    Pose(Dt);
    if(Lake) Lake->Advance(Dt,Camera->GetComponentLocation());
    if(Battle) Battle->Advance(Dt,Camera->GetComponentLocation());
}
void ABayouGuide::Pose(float Dt) {
    const bool Row=State==Mode::Pirogue, Fly=State==Mode::Flight;
    const double S=sin(Cycle),C=cos(Cycle),Bob=1.6*sin(Clock*1.7);
    if(Water) {
        Water->SetVectorParameterValue(TEXT("Pirogue"), FLinearColor(Boat.X*.01,Boat.Y*.01,FMath::DegreesToRadians(BoatAngle),1));
        Water->SetScalarParameterValue(TEXT("Speed"),Row?FMath::Abs(Speed)/460.f:0);
    }
    Pieces[0]->SetWorldLocationAndRotation(Boat+FVector(0,0,-7+Bob),FRotator(.46*sin(Clock),BoatAngle+180,1.25*S));
    for(int i=1;i<13;++i) Pieces[i]->SetVisibility(i==12?Fly&&!FirstPerson:!Fly&&(i==1?Row:!FirstPerson));
    auto Put=[&](int i,FVector P,FQuat R){Pieces[i]->SetRelativeLocationAndRotation(P,R*Facing);};
    if(Fly) {
        Pieces[12]->SetStaticMesh(Poses[FMath::FloorToInt(Cycle*Poses.Num()/(2*PI))%Poses.Num()]);
        Put(12,FVector(0,0,4*S),FRotator(2*C+ClimbAngle,0,BankAngle).Quaternion());
    } else {
        const double Swing=Row?S:S*FMath::Min(1.f,FMath::Abs(Speed)/180);
        const FVector Hip(Row?-22:0,0,Row?30+Bob:89+3*Swing*Swing);
        FQuat Body=FRotator(Row?-7-3*S:-3,Row?9*S:4*Swing,0).Quaternion();
        Put(2,Hip,Body);
        Put(3,Hip+Body.RotateVector(FVector(0,0,62.2)),FRotator(1.2*sin(Clock),FMath::Clamp(Look*.48f,-51.f,51.f),0).Quaternion());
        FVector Shaft=FVector(.34*S,-.56,.84).GetSafeNormal(), Centre(8+22*S,42,43+9*C+Bob);
        Put(1,Centre,Shaft.Rotation().Quaternion());
        for(int i=0;i<2;++i) {
            int Side=i*2-1;
            auto H=Hip+FVector(0,9.6*Side,0);
            auto Thigh=FRotator(Row?98:28*Side*Swing,0,0).Quaternion();
            Put(4+i,H,Thigh);
            Put(6+i,H+Thigh.RotateVector(FVector(0,0,-43)),FRotator(Row?50:28*Side*Swing-33*FMath::Max(0.,-Side*Swing),0,0).Quaternion());
            auto Shoulder=Hip+Body.RotateVector(FVector(0,21.3*Side,47));
            auto Arm=FRotator(-24*Swing*Side,0,-Side*6).Quaternion();
            auto Wrist=FRotator(12-24*Swing*Side,0,-Side*4).Quaternion();
            if(Row) {
                FVector Aim=Centre+Shaft*(i?10.5:77)-Shoulder;
                const double L=FMath::Clamp(Aim.Size(),10.,62.3);
                Aim.Normalize();
                FVector Bias(-.5,.65*Side,-1);
                Bias=(Bias-Aim*FVector::DotProduct(Aim,Bias)).GetSafeNormal();
                const double A=(29.1*29.1-33.5*33.5+L*L)/(2*L);
                FVector Upper=Aim*A+Bias*sqrt(FMath::Max(0.,29.1*29.1-A*A));
                Arm=FQuat::FindBetweenNormals(FVector::DownVector,Upper.GetSafeNormal());
                Wrist=FQuat::FindBetweenNormals(FVector::DownVector,(Aim*L-Upper).GetSafeNormal());
            }
            Put(8+i,Shoulder,Arm);
            Put(10+i,Shoulder+Arm.RotateVector(FVector(0,0,-29.1)),Wrist);
        }
    }
    FRotator View(Tilt,Look,0);
    FVector Focus(0,0,Fly?20:Row?81:142);
    auto Eye=FirstPerson?FVector(21,0,Fly?12:Row?106:166):Focus-View.Vector()*Zoom*(Fly?484:Row?605:414);
    if(!FirstPerson) {
        const FVector WorldEye=GetActorTransform().TransformPosition(Eye);
        const double MinHeight=FMath::Max(0.,Surface(WorldEye))+31-GetActorLocation().Z;
        Eye.Z=FMath::Max(Eye.Z,MinHeight);
        View=(Focus-Eye).Rotation();
    }
    if(Lake && State==Mode::Walking && !FirstPerson) {
        const FTransform PoseTransform=GetActorTransform();
        // Keep the chase camera in front of deckhands and spars in tight spaces.
        for(int step=1;step<=48;step++) {
            const FVector Test=FMath::Lerp(Focus,Eye,step/48.);
            if(Test.Z<204 && Lake->Obstacle(PoseTransform.TransformPosition(Test))) {
                Eye=FMath::Lerp(Focus,Eye,FMath::Max(.21,(step-2)/48.));
                break;
            }
        }
    }
    if(Port && !Fly && !FirstPerson) {
        auto Transform=GetActorTransform();
        auto From=Transform.TransformPosition(Focus);
        auto To=Transform.TransformPosition(Eye);
        for(auto& Box:Buildings) {
            float Hit;FVector Point,Normal;
            if(FMath::LineExtentBoxIntersection(Box,From,To,FVector(11),Point,Normal,Hit)) {
                To=Point+Normal*6;
            }
        }
        Eye=Transform.InverseTransformPosition(To);
    }
    Camera->SetRelativeLocationAndRotation(Eye,View);
}
FString ABayouGuide::Instructions() const {
    if(HiddenUI) return {};
    if(Lake && State==Mode::Walking) {
        for(auto& Ship:Lake->Line) if(FMath::Abs(GetActorLocation().Y-100*Ship.Y)<250)
            return FString::Printf(TEXT("No. %d     W S   Walk     A D   Turn     Q   Next deck     V   View     F   Heron     B   Pirogue"),Ship.Number);
    }
    if(Lake && State==Mode::Pirogue) return TEXT("W S   Paddle     A D   Turn     E   Board nearby gunboat     F   Heron     V   View     H   Hide");
    if(State==Mode::Flight) return TEXT("W S   Glide     A D   Turn     Space / Shift   Altitude     F   Land     B   Pirogue");
    if(State==Mode::Walking) return TEXT("W S   Walk     A D   Turn     Shift   Run     F   Heron     B   Pirogue");
    return TEXT("W S   Paddle     A D   Turn     E   Go ashore near bank     F   Heron     V   View     H   Hide");
}
void ABayouGuide::TestPorts(APlayerController* PC) {
    ++Check;
    auto Hit=[&](FKey Key,EInputEvent Kind){
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,Kind,FPlatformTime::Cycles64()));
    };
    auto Snap=[](const TCHAR* Name) {
        FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("Saved")/Name),false,false);
    };
    static int Chapter=0;
    if(Battle) {
        if(Check==18) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK dispatch delivered"));
            Battle->Seek(119.97f);Battle->Paused=false;
        }
        if(Check==38) Snap(TEXT("Epilogue.png"));
        if(Check==43 && Battle->Elapsed>=120) {Chapter=2;Hit(EKeys::G,IE_Pressed);}
    } else if(Lake) {
        if(Check==10) Hit(EKeys::P,IE_Pressed);
        if(Check==14) Hit(EKeys::P,IE_Released);
        if(Check==28) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK December replay %.2f"),Lake->Minute);
            Lake->Minute=129.98;
        }
        if(Check==42 && Lake->Minute>=130) Hit(EKeys::G,IE_Pressed);
    } else if(!Port) {
        if(Chapter==2 && Check==24) {UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK route complete"));FPlatformMisc::RequestExit(false);}
        if(Chapter==0 && Check==19) Hit(EKeys::I,IE_Pressed);
        if(Chapter==0 && Check==26) Snap(TEXT("Route.png"));
        if(Chapter==0 && Check==31) {Chapter=1;Hit(EKeys::G,IE_Pressed);}
    } else {
        if(Check==2) HiddenUI=true;
        if(Check==39) Snap(Port==6?TEXT("LandingParty.png"):TEXT("Square.png"));
        if(Check==45) {
            Control(EKeys::F);
            SetActorLocation(Port==6?FVector(2520,1960,1550):FVector(2960,-1660,2270));
            Course=Port==6?-122:-116; Tilt=Port==6?-18:-17;
        }
        if(Check==76) Snap(Port==6?TEXT("GrandeTerre.png"):TEXT("Orleans.png"));
        if(Check==81) {
            Travel(Port);

            Hit(EKeys::W,IE_Pressed); Hit(EKeys::LeftShift,IE_Pressed);
        }
        if(Check>81 && Objective()<3.3 && Speed>1) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK port %d objective %.1f m"),Port,Objective());
            Hit(EKeys::W,IE_Released); Hit(EKeys::LeftShift,IE_Released); Hit(EKeys::G,IE_Pressed);
        }
    }
    if(Check>1900) {UE_LOG(LogTemp,Error,TEXT("BAYOU_CHECK port timeout at %.1f"),Objective());FPlatformMisc::RequestExit(false);}
}

void ABayouGuide::TestJourney(APlayerController* PC) {
    static int Stage=0;
    ++Check;
    auto Hit=[&](FKey Key,EInputEvent Kind){
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,Kind,FPlatformTime::Cycles64()));
    };
    auto Snap=[](const TCHAR* Name) {
        FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("Saved")/Name),false,false);
    };
    if(!Battle) {
        if(Stage==0 && Check==32){Stage=1;Hit(EKeys::Two,IE_Pressed);}
        if(Stage==2 && Check==28) {UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK returned to bayou")); FPlatformMisc::RequestExit(false);}
    } else {
        if(Check==3) {Battle->Seek(46.7); Battle->Paused=true;}
        if(Check==38) Snap(TEXT("Controls.png"));
        if(Check==39) HiddenUI=true;
        if(Check==52) Snap(TEXT("Line.png"));
        if(Check==58) {Hit(EKeys::Three,IE_Pressed);HiddenUI=true;}
        if(Check==63) {Hit(EKeys::Three,IE_Released);UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK flight %d pause %.2f"),State==Mode::Flight,Battle->Elapsed);}
        if(Check==94) Snap(TEXT("Advance.png"));
        if(Check==100) {Course=-31;Switch(Mode::Walking,FVector(1960,-15000,135));Tilt=-4;FirstPerson=true;}
        if(Check==132) Snap(TEXT("Infantry.png"));
        if(Check==138) {FirstPerson=false;Hit(EKeys::Four,IE_Pressed);Battle->Seek(95);}
        if(Check==143) Hit(EKeys::Four,IE_Released);
        if(Check==168) Snap(TEXT("West.png"));
        if(Check==172) Hit(EKeys::Left,IE_Pressed);
        if(Check==178) {Hit(EKeys::Left,IE_Released); UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK rewind %.2f"),Battle->Elapsed);Hit(EKeys::T,IE_Pressed);}
        if(Check==183) {Hit(EKeys::T,IE_Released); UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK restart %.2f"),Battle->Elapsed);Control(EKeys::B); HiddenUI=false;}
        if(Check==199) {Control(EKeys::J);Snap(TEXT("River.png"));}
        if(Check==202) Hit(EKeys::E,IE_Pressed);
        if(Check==208) {
            UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK ashore %d"),State==Mode::Walking);
            Hit(EKeys::E,IE_Released);Stage=2;Hit(EKeys::One,IE_Pressed);
        }
    }
    if(Check>320) {UE_LOG(LogTemp,Error,TEXT("BAYOU_CHECK travel timeout"));FPlatformMisc::RequestExit(false);}
}
void ABayouHUD::DrawHUD() {
    Super::DrawHUD();
    auto* Guide=Cast<ABayouGuide>(GetOwningPawn());
    if(!Canvas || !Guide) return;
    FString Line=Guide->Instructions();
    if(Line.IsEmpty()) return;
    auto* Font=GEngine->GetMediumFont();
    const float Scale=FMath::Clamp(FMath::Min(Canvas->SizeX/1280.f,Canvas->SizeY/720.f),.56f,2.2f);
    float X=Canvas->SizeX/Scale,Y=Canvas->SizeY/Scale;
    FLinearColor Paper(.96,.911,.757),Gold(.93,.61,.235),Ink(.009,.017,.015,.81);
    auto Rect=[&](float L,float T,float W,float H,FLinearColor C){DrawRect(C,L*Scale,T*Scale,W*Scale,H*Scale);};
    auto Label=[&](FString Text,float L,float T,float S,FLinearColor C){DrawText(Text,C,L*Scale,T*Scale,Font,S*Scale);};
    auto* B=Guide->Battle.Get();
    if(auto* Lake=Guide->Lake.Get()) {
        int Time=630+FMath::FloorToInt(Lake->Minute+.0001);
        Rect(26,26,432,139,Ink);Rect(26,26,3,139,Gold);
        Label(TEXT("LAKE BORGNE     /     14 DECEMBER 1814"),44,38,1.1,Gold);
        Label(Lake->Phase(),44,63,1.32,Paper);
        Label(FString::Printf(TEXT("%d:%02d %s"),Time/60,Time%60,Time<720?TEXT("AM"):TEXT("PM")),353,65,1.06,Paper);
        Rect(44,96,392,2,FLinearColor(.21,.18,.13));
        Rect(44,96,392*Lake->Minute/130,2,Gold);
        for(double Mark:Lake->Marks) Rect(43+392*Mark/130,93,3,8,Gold);
        Label(Lake->Paused?TEXT("P  Play"):TEXT("P  Pause"),44,110,1,Gold);
        Label(TEXT("Arrows  Chapters     T  Restart     C  View"),123,110,1,Paper);
        Label(TEXT("Q  Decks    L  IDs    J  Notes    G  Chalmette    H  Hide"),44,135,1,Paper);
        if(Lake->Journal) {
            Rect(26,174,519,156,Ink);
            Label(TEXT("THE APPROACH TO NEW ORLEANS"),44,188,1.1,Gold);
            const TCHAR* Notes[]={TEXT("Thomas ap Catesby Jones commands five US gunboats."),TEXT("British sailors row into their fire and board No. 156."),TEXT("After taking the flagship they turn its gun on the line."),TEXT("The two-minute replay compresses time and distance."),TEXT("Crew sizes, approach lanes and some times are estimates.")};
            for(int i=0;i<5;i++) Label(Notes[i],44,215+i*21,1.03,Paper);
        }
        if(Lake->Labels) {
            TArray<FVector2D> Placed;
            for(auto& Ship:Lake->Line) {
                FVector2D Pixel;
                if(!GetOwningPlayerController()->ProjectWorldLocationToScreen(FVector(Ship.X*100,Ship.Y*100,1270),Pixel,true)) continue;
                Pixel/=Scale;
                if(Pixel.X<60 || Pixel.X>X-60 || Pixel.Y<15 || Pixel.Y>Y-76) continue;
                if(Pixel.X<515 && Pixel.Y<180) continue;
                if(Lake->Journal && Pixel.X<605 && Pixel.Y<345) continue;
                if(Pixel.X>X-502 && Pixel.Y<104) continue;
                if(Placed.ContainsByPredicate([&](FVector2D P){return FMath::Abs(P.X-Pixel.X)<122 && FMath::Abs(P.Y-Pixel.Y)<28;})) continue;
                Placed.Add(Pixel);
                bool Taken=Lake->Minute>=Ship.End;
                Rect(Pixel.X-55,Pixel.Y-11,110,24,Ink);
                Label(FString::Printf(TEXT("No. %d%s"),Ship.Number,Taken?TEXT("  taken"):TEXT("")),Pixel.X-(Taken?46:26),Pixel.Y-8,.96,Taken?Gold:Paper);
            }
        }
    } else {
    int Port=Guide->Port;
    Rect(26,26,404,B?109:Port?93:67,Ink);Rect(26,26,3,B?109:Port?93:67,Gold);
    if(Port) {
        bool City=Port==5;
        Label(City?TEXT("NEW ORLEANS     /     PLACE D'ARMES"):TEXT("GRANDE TERRE     /     3 SEPTEMBER 1814"),44,37,1.12,Gold);
        double D=Guide->Objective();
        FString Prompt=D<5 ? (City?TEXT("G   Continue to Lake Borgne"):TEXT("G   Carry the dispatch to New Orleans")) :
            FString::Printf(TEXT("%s     %.0f m"),City?TEXT("Approach the cathedral"):TEXT("Find the landing party"),D);
        Label(Prompt,44,63,1.12,Paper);Label(TEXT("J   Field notes       G   Continue on foot near the marker"),44,89,.94,Paper);
        FVector2D Pixel;
        FVector Target(0,City?-6930:-970,337);
        if(D>5 && GetOwningPlayerController()->ProjectWorldLocationToScreen(Target,Pixel,true)) {
            float U=Pixel.X/Scale,V=Pixel.Y/Scale;
            if(V>126 && V<Y-65 && U>24 && U<X-25) {
                Rect(U-5,V-5,10,10,Ink);Rect(U-3,V-3,6,6,Gold);
            }
        }
        if(D<5 && !Guide->ReadNotes) {
            Rect(26,130,535,97,Ink);
            Label(City?TEXT("WORD REACHES THE CITY"):TEXT("A PROPOSAL FOR LAFITTE"),44,144,1.09,Gold);
            Label(City?TEXT("In December, British launches approach the gunboats."):
                TEXT("British officers offer money, land and a commission for help."),44,171,1.01,Paper);
            Label(City?TEXT("Follow the approach across Lake Borgne."):
                TEXT("Lafitte stalls for time. Carry word to the city in this fictional errand."),44,193,1.01,Paper);
        }
        if(Guide->ReadNotes) {
            Rect(26,130,526,141,Ink);
            Label(City?TEXT("THE PARADE GROUND"):TEXT("THE BRITISH OFFER"),44,145,1.09,Gold);
            const TCHAR* Town[]={TEXT("The cathedral, Cabildo and Presbytere face the river across"),TEXT("the Place d'Armes. The central tower and the taller roofs of"),TEXT("today's square came later. Walk to the cathedral to see"),TEXT("the next chapter on Lake Borgne, 14 December 1814.")};
            const TCHAR* Camp[]={TEXT("British officers sought Jean Lafitte's help. He delayed and"),TEXT("alerted Louisiana officials. Baratarians smuggled goods and"),TEXT("trafficked enslaved people. This camp and the mission to"),TEXT("carry word to New Orleans are fictional reconstructions.")};
            for(int i=0;i<4;i++) Label(City?Town[i]:Camp[i],44,172+i*21,1.04,Paper);
        }
    } else {
    Label(B?TEXT("CHALMETTE     /     8 JANUARY 1815"):TEXT("BAYOU 1815     /     BARATARIA"),44,37,1.15,Gold);
    if(B) {
        Label(B->Phase(),44,61,1.39,Paper);
        int T=FMath::FloorToInt(B->Elapsed);
        Label(FString::Printf(TEXT("%d:%02d   %s"),T/60,T%60,B->Paused?TEXT("PAUSED"):TEXT("LIVE")),312,64,.92,Paper);
        Rect(44,91,365,2,FLinearColor(.18,.16,.11));Rect(44,91,365*B->Elapsed/120,2,Gold);
        Label(TEXT("P  Pause     Arrows  Seek     T  Restart     J  Field notes"),44,102,.96,Paper);
        if(B->Journal) {
            Rect(26,144,502,178,Ink);
            Label(TEXT("THE RIVER AND THE LINE"),44,158,1.15,Gold);
            const TCHAR* Notes[]={TEXT("The Rodriguez Canal runs from the Mississippi to the swamp."),TEXT("Regulars, militia, free men of color and Baratarians defended"),TEXT("the line. Enslaved workers helped build the earthworks."),
            TEXT("The British gained ground on the west bank, but their main"),TEXT("assault failed across the river. This two-minute reconstruction"),TEXT("compresses distances, numbers and the timing of the attacks.")};
            for(int i=0;i<6;i++) Label(Notes[i],44,187+20*i,1.02,Paper);
        }
    } else Label(TEXT("G   Begin the dispatch       I   Route and keys"),44,63,1.01,Paper);
    }
    }
    Rect(X-443,26,417,64,Ink);
    Label(TEXT("1  Bayou     2  Line Jackson     3  Approach     4  West bank"),X-427,38,.99,Paper);
    Label(TEXT("5  New Orleans     6  Grande Terre     7  Lake Borgne"),X-427,62,.99,Paper);
    Rect(X-443,90,417,26,Ink);
    Label(TEXT("I  Route and keys      V  View      H  Hide      Esc  Exit"),X-427,93,.97,Gold);
    if(B && B->Elapsed>=120 && !B->Journal) {
        Rect(26,145,500,121,Ink);
        Label(TEXT("END OF THE JOURNEY     /     8 JANUARY"),44,158,1.1,Gold);
        Label(TEXT("The British took the west bank, but the main attack"),44,184,1.04,Paper);
        Label(TEXT("failed. New Orleans remained in American hands."),44,205,1.04,Paper);
        Label(TEXT("G   Return to Barataria      T   Replay the battle"),44,234,1,Gold);
    }
    if(Guide->RouteCard) {
        float L=.5f*X-310,Top=.5f*Y-157;
        Rect(L,Top,620,314,FLinearColor(.009,.017,.015,.96));
        Rect(L,Top,4,314,Gold);
        Label(TEXT("BAYOU 1815     /     THE JOURNEY"),L+24,Top+17,1.35,Gold);
        const TCHAR* Steps[]={
            TEXT("1    Barataria       Paddle, walk or fly. Press G for the dispatch."),
            TEXT("6    Grande Terre       Walk straight to the marker. Press G."),
            TEXT("5    New Orleans       Cross the square to the cathedral. Press G."),
            TEXT("7    Lake Borgne       P starts the replay. Q visits decks. G moves on."),
            TEXT("2    Chalmette       Watch both banks with 3 and 4. G returns at the end.")};
        for(int j=0;j<5;j++) Label(Steps[j],L+24,Top+58+29*j,1.01,Paper);
        Rect(L+24,Top+207,563,1,Gold);
        Label(TEXT("W S  Move    A D  Turn    Mouse  Look    E  Land or board    B  Boat"),L+24,Top+222,1,Paper);
        Label(TEXT("F  Heron    Space / Shift  Height    P  Pause battle    J  Notes"),L+24,Top+247,1,Paper);
        Label(TEXT("I  Close this guide      R  Recenter view      Esc  Exit game"),L+24,Top+277,1,Gold);
    }
    float W,H;
    GetTextSize(Line,W,H,Font,Scale);
    DrawRect(Ink,.5f*(Canvas->SizeX-W)-15*Scale,(Y-55)*Scale,W+30*Scale,H+18*Scale);
    DrawText(Line,Paper,.5f*(Canvas->SizeX-W),(Y-46)*Scale,Font,Scale);
}

void ABayouGuide::TestLake(APlayerController* PC) {
    static int Stage=0;
    ++Check;
    auto Hit=[&](FKey Key,EInputEvent Kind) {
        PC->InputKey(FInputKeyEventArgs(nullptr,FInputDeviceId::CreateFromInternalId(0),Key,Kind,FPlatformTime::Cycles64()));
    };
    auto Tap=[&](int Frame,FKey Key){
        if(Check==Frame) Hit(Key,IE_Pressed);
        if(Check==Frame+3) Hit(Key,IE_Released);
    };
    auto Snap=[](const TCHAR* Name) {
        FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("Saved")/Name),false,false);
    };
    if(Check>490) {UE_LOG(LogTemp,Error,TEXT("BAYOU_CHECK lake timeout"));FPlatformMisc::RequestExit(false);return;}
    if(!Lake) {
        if(Stage==0) Tap(18,EKeys::Seven);
        else if(Check==14) {UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK returned to bayou"));FPlatformMisc::RequestExit(false);}
        return;
    }
    Stage=1;
    Tap(5,EKeys::Right);
    if(Check==32) Snap(TEXT("Lake.png"));
    Tap(35,EKeys::B);
    if(Check==48) Snap(TEXT("Alongside.png"));
    Tap(50,EKeys::E);
    if(Check==57) UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK boarded %d height %.1f"),State==Mode::Walking,GetActorLocation().Z);
    Tap(59,EKeys::V);
    if(Check==74) Snap(TEXT("OnDeck.png"));
    Tap(76,EKeys::C);
    Tap(77,EKeys::Right);
    Tap(81,EKeys::H);
    if(Check==104) Snap(TEXT("FirstWave.png"));
    Tap(107,EKeys::C);
    Tap(109,EKeys::L);
    Tap(111,EKeys::H);
    if(Check==135) Snap(TEXT("Fleet.png"));
    if(Check==136) UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK lake chapter %.2f labels %d view %d"),Lake->Minute,Lake->Labels,Lake->View);
    Tap(138,EKeys::Right);
    Tap(139,EKeys::Seven);
    Tap(140,EKeys::H);
    if(Check==164) Snap(TEXT("Boarding.png"));
    Tap(166,EKeys::P);
    Tap(167,EKeys::V);
    if(Check==186) Snap(TEXT("Flagship.png"));
    if(Check==187) UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK resume %.2f"),Lake->Minute);
    Tap(188,EKeys::Right);
    if(Check==195) UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK surrender %.2f paused %d"),Lake->Minute,Lake->Paused);
    Tap(196,EKeys::Left);
    if(Check==204) UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK lake rewind %.2f"),Lake->Minute);
    Tap(205,EKeys::T);
    if(Check==213) UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK lake restart %.2f"),Lake->Minute);
    if(Check==215) {
        Lake->Minute=57;Lake->Paused=true;
        SetActorLocation(FVector(3550,-973,378));Course=24;Tilt=-7;
    }
    if(Check==246) Snap(TEXT("Launches.png"));
    if(Check==249) {
        Lake->Minute=22;Lake->Paused=true;
    }
    Tap(250,EKeys::Q);
    if(Check==273) Snap(TEXT("Watch.png"));
    if(Check==275) {Look=114;Tilt=-5;}
    if(Check==299) Snap(TEXT("Lookout.png"));
    for(int N=0;N<5;N++) {
        Tap(304+N*8,EKeys::Q);
        if(Check==302+N*8) UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK deck %d clear %d"),Lake->Line[Lake->Station].Number,!Blocked(GetActorLocation()) && State==Mode::Walking);
    }
    if(Check==349) {
        UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK maximum grip error %.6f cm"),Lake->MaxGripError);
        Lake->Minute=57;Lake->Paused=false;
        Course=147;Switch(Mode::Flight,FVector(5900,-1110,212));Tilt=-10;
    }
    if(Check==379) Snap(TEXT("Stroke.png"));
    if(Check==413) Snap(TEXT("Recovery.png"));
    if(Check==414) {
        Lake->Minute=34.68;Lake->Paused=true;
        for(int i=0;i<4;i++) Control(EKeys::C);
        UE_LOG(LogTemp,Display,TEXT("BAYOU_CHECK quarterdeck %d"),FirstPerson && Lake->View==4);
    }
    if(Check==437) Snap(TEXT("Quarterdeck.png"));
    if(Check==438) {
        Course=161;Switch(Mode::Flight,FVector(3190,-695,293));Tilt=-6;
    }
    if(Check==465) Snap(TEXT("Cutwater.png"));
    Tap(468,EKeys::One);
}
